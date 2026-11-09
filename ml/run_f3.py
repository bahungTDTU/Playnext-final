"""F3 workers: train/validation first; development evaluation requires global lock."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import time
import numpy as np
from ml.models import Baselines
from ml.advanced import BPR, Advanced
from ml.semantic import Semantic, item_text, encode
from ml.course_models import apriori, association_rules, Association
from ml.course_analysis import eda, uncertainty, error_analysis
from ml.evaluation import evaluate
from ml.run_m4 import validation_score
from ml.final_context import load_training_context, load_evaluation_cases
from scripts.f1_common import ROOT, sha, now, save
from scripts.prepare_f3 import read, write_new
from scripts.f3_common import execution_plan, hashes, require_lock


def context(plan, seed):
    source = plan['source']
    dataset = ROOT / source['dataset']
    pin = plan['pins'][source['dataset'] + '/manifest.json']
    return dataset, pin, load_training_context(dataset, seed, pin)


def train(run, seed, plan):
    folder = run / f'seed{seed}' / 'train'
    folder.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    dataset, pin, ctx = context(plan, seed)
    grid = plan['search']['advanced']
    base = Baselines().fit(ctx['train_histories'], ctx['games'], grid['neighbors_grid'][0])
    if base.catalog != ctx['catalog'] or (base.interactions != ctx['interactions']).nnz:
        raise ValueError('Fitted baseline differs from accepted train context')
    levels = load_evaluation_cases(dataset, seed, 'validation', pin)['common']
    trials = []

    def record(family, parameters, model, **extra):
        row = {'family': family, 'parameters': parameters,
               **validation_score(model, family, levels), **extra}
        trials.append(row)
        save(folder / 'trials.json', trials)
        print(f'seed={seed} trial={len(trials)} {family} NDCG={row["mean_ndcg"]:.6f}', flush=True)
        return row['mean_ndcg']

    best_score, best_n = -1, None
    for n in grid['neighbors_grid']:
        base.cf = base.build_cf(n)
        score = record('itemcf', {'neighbors': n}, base)
        if score > best_score:
            best_score, best_n = score, n
    base.neighbors = best_n
    base.cf = base.build_cf(best_n)
    options = grid['bpr']
    best_score, best_bpr = -1, None
    for dimension, reg, epochs in itertools.product(options['dimensions'], options['regularizations'], options['epochs']):
        params = {k: v for k, v in options.items() if k not in ('dimensions', 'regularizations', 'epochs')}
        params.update(dimension=dimension, regularization=reg, epochs=epochs)
        start = time.perf_counter()
        bpr = BPR().fit(base.interactions, params, seed)
        score = record('bpr', params, Advanced(base, bpr), fit_seconds=time.perf_counter()-start,
                       loss_history=bpr.loss_history)
        if score > best_score:
            best_score, best_bpr = score, bpr
    model = Advanced(base, best_bpr)
    for family, key, values in (('hybrid_fixed', 'alpha', grid['alpha_grid']),
                                ('hybrid_adaptive', 'a', grid['adaptive_a_grid'])):
        best_score, best_value = -1, None
        for value in values:
            model.selection[key] = value
            score = record(family, {key: value}, model)
            if score > best_score:
                best_score, best_value = score, value
        model.selection[key] = best_value
    family_scores = {name: validation_score(model, name, levels)['mean_ndcg'] for name in ('hybrid_fixed', 'hybrid_adaptive')}
    model.selection['mmr_base'] = max(family_scores, key=family_scores.get)
    model.selection['mmr_pool_size'] = grid['mmr_pool_size']
    best_score, best_value = -1, None
    tradeoffs = []
    for value in grid['mmr_lambda_grid']:
        model.selection['mmr_lambda'] = value
        score = record('hybrid_mmr', {'lambda': value, 'base': model.selection['mmr_base']}, model)
        for support in ('1', '3', '5'):
            summary, _ = evaluate(model, 'hybrid_mmr', levels[support])
            tradeoffs.append({'lambda': value, 'support': int(support), **summary})
        if score > best_score:
            best_score, best_value = score, value
    model.selection['mmr_lambda'] = best_value
    write_new(folder / 'mmr-validation-tradeoffs.json', tradeoffs)
    # Tags/genres only, exactly the same information as the TF-IDF comparator.
    semantic_config = plan['search']['semantic']
    texts = [item_text(ctx['games'][i]) for i in base.catalog]
    start = time.perf_counter()
    vectors, encoding = encode(texts, ROOT / 'artifacts/encoders/all-MiniLM-L6-v2', semantic_config)
    encoding.update(seconds=time.perf_counter()-start,
                    texts_sha256=hashlib.sha256(json.dumps(texts, ensure_ascii=False).encode()).hexdigest(),
                    config=semantic_config)
    semantic = Semantic(model, vectors)
    best_score, best_alpha = -1, None
    for alpha in semantic_config['alpha_grid']:
        semantic.alpha = alpha
        score = record('semantic_hybrid', {'alpha': alpha}, semantic)
        if score > best_score:
            best_score, best_alpha = score, alpha
    semantic.alpha = best_alpha
    assoc_config = plan['search']['association']
    baskets = [ctx['train_histories'][u] for u in ctx['train_users']]
    start = time.perf_counter()
    counts, trace = apriori(baskets, min(assoc_config['min_count_grid']), assoc_config['max_size'], assoc_config['max_candidates'])
    mining_seconds = time.perf_counter()-start
    best_score, selected_rules, selected_assoc = -1, None, None
    for minimum, confidence in itertools.product(assoc_config['min_count_grid'], assoc_config['min_confidence_grid']):
        rules = association_rules(counts, len(baskets), minimum, confidence, assoc_config['min_lift'], assoc_config['max_rules'])
        params = {'min_count': minimum, 'min_confidence': confidence}
        score = record('association', params, Association(base, rules), rules=len(rules))
        if score > best_score:
            best_score, selected_rules, selected_assoc = score, rules, params
    if dict(Counter(r['family'] for r in trials)) != plan['trial_counts_per_seed']:
        raise ValueError('Trial budget incomplete')
    model.save(folder / 'model')
    np.save(folder / 'embeddings.npy', vectors, allow_pickle=False)
    write_new(folder / 'encoding.json', encoding)
    write_new(folder / 'rules.json', selected_rules)
    write_new(folder / 'association-mining.json', {'trace': trace, 'seconds': mining_seconds,
              'transactions': len(baskets), 'itemsets': [{'items': list(items), 'count': count} for items, count in sorted(counts.items())]})
    train_eda = eda(base, ctx['train_histories'], ctx['games'], {})
    # Titles were deliberately not loaded into training features; absence is not a data-quality claim.
    train_eda['missing_metadata'].pop('title', None)
    write_new(folder / 'train-eda.json', train_eda)
    selection = {'seed': seed, 'neighbors': best_n, 'bpr': best_bpr.config,
                 **model.selection, 'semantic_alpha': best_alpha, 'association': selected_assoc,
                 'criterion': plan['selection']['criterion'], 'tie_break': plan['selection']['tie_break'],
                 'locked_at_utc': now(), 'trials_sha256': sha(folder / 'trials.json')}
    write_new(folder / 'selection.json', selection)
    write_new(folder / 'complete.json', {'seed': seed, 'completed_at_utc': now(),
              'plan_sha256': sha(run / 'plan.json'), 'seconds': time.perf_counter()-started,
              'files': hashes(folder), 'test_evaluation': False})
    print(f'seed={seed} training/validation complete; development-test not scored by this phase', flush=True)


def load_models(folder):
    advanced = Advanced.load(folder / 'model')
    selection = read(folder / 'selection.json')
    semantic = Semantic(advanced, np.load(folder / 'embeddings.npy', allow_pickle=False), selection['semantic_alpha'])
    association = Association(advanced.base, read(folder / 'rules.json'))
    return advanced, semantic, association


def evaluator(name, advanced, semantic, association):
    return association if name == 'association' else semantic if name.startswith('semantic') else advanced


def evaluate_seed(run, seed, plan):
    require_lock(run, plan)
    folder = run / f'seed{seed}' / 'evaluation'
    folder.mkdir(parents=True, exist_ok=False)
    write_new(folder / 'started.json', {'at_utc': now(), 'all_seeds_lock_sha256': sha(run / 'all-seeds-lock.json')})
    train_folder = run / f'seed{seed}' / 'train'
    advanced, semantic, association = load_models(train_folder)
    dataset, pin, ctx = context(plan, seed)
    metrics, predictions = [], []
    for part in ('validation', 'test'):
        cases = load_evaluation_cases(dataset, seed, part, pin)
        for cohort, levels in cases.items():
            for support, user_cases in levels.items():
                for name in plan['models']:
                    model = evaluator(name, advanced, semantic, association)
                    summary, detailed = evaluate(model, name, user_cases)
                    meta = {'seed': seed, 'split': part, 'cohort': cohort, 'support_size': int(support), 'model': name}
                    metrics.append({**meta, **summary, 'query_items': sum(len(c['query']) for c in user_cases)})
                    predictions.extend({**meta, **r} for r in detailed)
        print(f'seed={seed} evaluated {part}', flush=True)
    with (folder / 'predictions.jsonl').open('x', encoding='utf-8') as handle:
        for row in predictions:
            handle.write(json.dumps(row, sort_keys=True) + '\n')
    write_new(folder / 'metrics.json', metrics)
    write_new(folder / 'intervals.json', uncertainty(predictions, plan['bootstrap'], seed, advanced.selection['mmr_base']))
    write_new(folder / 'errors.json', error_analysis(predictions, advanced.base, ctx['games']))
    zero = {}
    popular = advanced.recommend('popular', [])[0]
    for name in plan['models']:
        ranking, reason = evaluator(name, advanced, semantic, association).recommend(name, [])
        if ranking != popular:
            raise ValueError('Zero-history fallback differs from Popular')
        zero[name] = {'ranking': [i for i, _ in ranking], 'reason': reason, 'ranking_quality': 'NOT RUN'}
    write_new(folder / 'zero-history.json', zero)
    benchmark = []
    common = load_evaluation_cases(dataset, seed, 'validation', pin)['common']
    for name in plan['models']:
        model = evaluator(name, advanced, semantic, association)
        for support in ('1', '3', '5'):
            times = []
            for case in common[support][:30]:
                advanced._cache.clear()
                start = time.perf_counter()
                model.recommend(name, case['support'])
                times.append((time.perf_counter()-start)*1000)
            benchmark.append({'model': name, 'support': int(support), 'calls': len(times), 'latency_ms': times,
                              'p50_ms': float(np.percentile(times, 50)), 'p95_ms': float(np.percentile(times, 95))})
    write_new(folder / 'benchmark.json', {'scope': 'Local single-thread inference; first 30 validation common users per support; one pass; fold-in cache cleared per call; not API or throughput', 'rows': benchmark})
    write_new(folder / 'complete.json', {'completed_at_utc': now(), 'files': hashes(folder),
              'predictions': len(predictions), 'metric_rows': len(metrics)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--phase', choices=('train', 'evaluate'), required=True)
    args = parser.parse_args()
    run = (ROOT / args.run).resolve()
    if not run.is_relative_to((ROOT / 'output/final/f3').resolve()):
        raise ValueError('Run outside F3 namespace')
    plan = execution_plan(run)
    if args.seed not in plan['seeds']:
        raise ValueError('Seed outside frozen plan')
    (train if args.phase == 'train' else evaluate_seed)(run, args.seed, plan)


if __name__ == '__main__':
    main()
