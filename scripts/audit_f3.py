"""Read-only F3 reconstruction/ranking replay and independent metric aggregation."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import argparse
from collections import Counter, defaultdict
import itertools
import json
import math
from pathlib import Path
import numpy as np
from ml.run_f3 import context, load_models, evaluator
from ml.models import Baselines
from ml.advanced import BPR
from ml.semantic import item_text, encode
from ml.course_models import apriori, association_rules
from ml.course_analysis import uncertainty, error_analysis
from ml.final_context import load_evaluation_cases
from scripts.f1_common import ROOT, sha, now
from scripts.prepare_f3 import read, write_new, checked
from scripts.f3_common import execution_plan, require_lock


def close(a, b):
    if a is None or b is None:
        assert a is b
    else:
        assert math.isfinite(a) and math.isfinite(b) and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-12), (a, b)


def metric_oracle(ranking, query):
    relevant = set(query)
    hits = [int(item in relevant) for item in ranking[:10]]
    dcg = sum(hit / math.log2(position+2) for position, hit in enumerate(hits))
    ideal = sum(1 / math.log2(position+2) for position in range(min(10, len(relevant))))
    return sum(hits)/len(relevant) if relevant else 0., dcg/ideal if ideal else 0.


def aggregate_oracle(rows, base):
    union, diversity, popularities = set(), [], []
    reasons = Counter()
    for row in rows:
        union.update(row['ranking'])
        indices = [base.index[item] for item in row['ranking']]
        popularities.append(float(base.popularity[indices].mean()) if indices else 0.)
        vectors = base.features[indices].toarray()  # At most ten rows, never user x catalog.
        valid = [v for v in vectors if np.any(v)]
        values = [1-float(np.dot(a, b)) for a, b in itertools.combinations(valid, 2)]
        if values:
            diversity.append(sum(values)/len(values))
        if row['fallback']:
            reasons[row['fallback']] += 1
    mean = lambda xs: sum(xs)/len(xs) if xs else None
    return {'users': len(rows), 'catalog_size': len(base.catalog),
            'candidates_per_user': len(base.catalog)-len(rows[0]['support']) if rows else None,
            'recall_at_10': mean([r['recall_at_10'] for r in rows]),
            'ndcg_at_10': mean([r['ndcg_at_10'] for r in rows]),
            'coverage_at_10': len(union)/len(base.catalog) if rows else None,
            'ild': mean(diversity), 'ild_excluded_users': len(rows)-len(diversity),
            'average_recommendation_popularity': mean(popularities), 'fallback_counts': dict(reasons),
            'query_items': sum(len(r['query']) for r in rows)}


def audit_seed(run, seed, plan):
    lock = require_lock(run, plan)
    train = run / f'seed{seed}' / 'train'
    folder = run / f'seed{seed}' / 'evaluation'
    started = read(folder / 'started.json')
    assert started['all_seeds_lock_sha256'] == sha(run / 'all-seeds-lock.json')
    assert started['at_utc'] >= lock['locked_at_utc']
    for name, expected in read(folder / 'complete.json')['files'].items():
        checked(folder, name, expected)
    advanced, semantic, association = load_models(train)
    dataset, pin, ctx = context(plan, seed)
    selection = read(train / 'selection.json')
    trials = read(train / 'trials.json')
    assert selection['trials_sha256'] == sha(train / 'trials.json')
    assert selection['locked_at_utc'] < lock['locked_at_utc']
    assert dict(Counter(t['family'] for t in trials)) == plan['trial_counts_per_seed']
    best = {name: max([t for t in trials if t['family'] == name], key=lambda t: t['mean_ndcg'])
            for name in plan['trial_counts_per_seed']}
    for row in trials:
        close(row['mean_ndcg'], sum(row['ndcg_by_support'])/3)
    assert selection['neighbors'] == best['itemcf']['parameters']['neighbors']
    assert selection['bpr'] == best['bpr']['parameters'] == advanced.bpr.config
    for key, family, parameter in [('alpha', 'hybrid_fixed', 'alpha'), ('a', 'hybrid_adaptive', 'a'),
                                   ('mmr_lambda', 'hybrid_mmr', 'lambda'), ('semantic_alpha', 'semantic_hybrid', 'alpha')]:
        assert selection[key] == best[family]['parameters'][parameter]
    assert selection['association'] == best['association']['parameters']
    expected_base = max(('hybrid_fixed', 'hybrid_adaptive'), key=lambda f: best[f]['mean_ndcg'])
    assert selection['mmr_base'] == expected_base
    # Rebuild only from train, independently of saved fitted arrays.
    rebuilt = Baselines().fit(ctx['train_histories'], ctx['games'], selection['neighbors'])
    assert rebuilt.catalog == advanced.catalog == ctx['catalog']
    for key in ('interactions', 'features', 'cf'):
        assert (getattr(rebuilt, key) != getattr(advanced.base, key)).nnz == 0
    assert (rebuilt.interactions != ctx['interactions']).nnz == 0
    assert np.array_equal(rebuilt.popularity, advanced.popularity)
    repeated_bpr = BPR().fit(ctx['interactions'], selection['bpr'], seed)
    assert np.array_equal(repeated_bpr.items, advanced.bpr.items)
    vectors, _ = encode([item_text(ctx['games'][i]) for i in ctx['catalog']],
                        ROOT / 'artifacts/encoders/all-MiniLM-L6-v2', plan['search']['semantic'])
    assert np.array_equal(vectors, semantic.vectors)
    cfg = plan['search']['association']
    counts, trace = apriori([ctx['train_histories'][u] for u in ctx['train_users']],
                            min(cfg['min_count_grid']), cfg['max_size'], cfg['max_candidates'])
    mining = read(train / 'association-mining.json')
    assert trace == mining['trace']
    assert mining['itemsets'] == [{'items': list(k), 'count': v} for k, v in sorted(counts.items())]
    rules = association_rules(counts, len(ctx['train_users']), selection['association']['min_count'],
                              selection['association']['min_confidence'], cfg['min_lift'], cfg['max_rules'])
    assert rules == association.rules
    cases = {part: load_evaluation_cases(dataset, seed, part, pin) for part in ('validation', 'test')}
    expected = {}
    for part, cohorts in cases.items():
        for cohort, levels in cohorts.items():
            for support, entries in levels.items():
                for case in entries:
                    for model in plan['models']:
                        expected[(part, cohort, int(support), model, case['user_id'])] = case
    grouped = defaultdict(list)
    predictions = []
    seen = set()
    frozen_items = advanced.bpr.items.copy()
    with (folder / 'predictions.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            key = (row['split'], row['cohort'], row['support_size'], row['model'], row['user_id'])
            assert key not in seen and key in expected and row['seed'] == seed
            seen.add(key)
            case = expected[key]
            assert row['support'] == case['support'] and row['query'] == case['query']
            ranking = row['ranking']
            allowed = set(ctx['catalog'])-set(case['support'])
            assert len(ranking) == len(set(ranking)) == min(10, len(allowed)) and set(ranking) <= allowed
            replay, reason = evaluator(row['model'], advanced, semantic, association).recommend(row['model'], case['support'])
            assert ranking == [i for i, _ in replay] and row['fallback'] == reason
            recall, ndcg = metric_oracle(ranking, case['query'])
            close(recall, row['recall_at_10']); close(ndcg, row['ndcg_at_10'])
            grouped[key[:4]].append(row)
            predictions.append(row)
    assert seen == set(expected) and np.array_equal(frozen_items, advanced.bpr.items)
    metrics = read(folder / 'metrics.json')
    expected_groups = {(p, c, int(k), m) for p, cs in cases.items() for c, ls in cs.items()
                       for k in ls for m in plan['models']}
    assert len(metrics) == len(expected_groups)
    observed_groups = set()
    for metric in metrics:
        key = metric['split'], metric['cohort'], metric['support_size'], metric['model']
        assert key in expected_groups and key not in observed_groups
        observed_groups.add(key)
        values = aggregate_oracle(grouped[key], rebuilt)
        for field, expected_value in values.items():
            if isinstance(expected_value, dict):
                assert metric[field] == expected_value
            else:
                close(metric[field], expected_value)
    # Selected trial scores must equal independently re-evaluated validation rows.
    for family, trial in best.items():
        scores = [next(m['ndcg_at_10'] for m in metrics if m['split']=='validation' and
                       m['cohort']=='common' and m['support_size']==k and m['model']==family) for k in (1,3,5)]
        close(sum(scores)/3, trial['mean_ndcg'])
    assert read(folder / 'intervals.json') == uncertainty(predictions, plan['bootstrap'], seed, selection['mmr_base'])
    assert read(folder / 'errors.json') == error_analysis(predictions, rebuilt, ctx['games'])
    return {'seed': seed, 'predictions': len(predictions), 'metric_rows': len(metrics),
            'trial_count': len(trials), 'rankings_replayed_exact': True,
            'selected_bpr_refit_exact': True, 'encoder_replay_exact': True,
            'train_matrices_rebuilt_exact': True, 'association_rebuilt_exact': True,
            'support_only_item_factors_unchanged': True,
            'interval_rows': len(read(folder / 'intervals.json'))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--seed', type=int, required=True)
    args = p.parse_args()
    run = (ROOT / args.run).resolve()
    plan = execution_plan(run)
    if args.seed not in plan['seeds']:
        raise ValueError('Seed outside frozen plan')
    result = audit_seed(run, args.seed, plan)
    write_new(run / f'audit-seed{args.seed}.json', {'status': 'passed', 'at_utc': now(), **result})
    print(json.dumps(result))


if __name__ == '__main__':
    main()
