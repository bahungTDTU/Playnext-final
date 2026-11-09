"""Independent reconstruction of F2 splits, cohorts, train CSR and full-catalog candidates."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from scipy import sparse
from scripts.f1_common import ROOT, sha, signature


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def oracle_cases(users, histories, catalog, seed):
    cases, audits = {}, {}
    for cohort in ('common', 'short_observed'):
        cases[cohort] = {}
        for k in (1, 3, 5):
            rows = []
            counts = dict(total_split_users=len(users), eligible_history=0, support_outside_users=0,
                          support_items_total=0, support_items_outside=0, query_items_total=0,
                          query_items_outside=0, empty_query_users=0, included_users=0)
            for u in sorted(users):
                items = sorted(histories[u])
                n = len(items)
                if (cohort == 'common' and n < 6) or (cohort == 'short_observed' and not k + 1 <= n <= 5):
                    continue
                counts['eligible_history'] += 1
                key = int(hashlib.sha256(f'{seed}:{u}'.encode()).hexdigest(), 16)
                random.Random(key).shuffle(items)
                size = 5 if cohort == 'common' else k
                pool, targets = items[:size], items[size:]
                outside_support = [i for i in pool if i not in catalog]
                query = sorted(i for i in targets if i in catalog)
                counts['support_items_total'] += size
                counts['support_items_outside'] += len(outside_support)
                counts['query_items_total'] += len(targets)
                counts['query_items_outside'] += len(targets) - len(query)
                if outside_support:
                    counts['support_outside_users'] += 1
                elif not query:
                    counts['empty_query_users'] += 1
                else:
                    counts['included_users'] += 1
                    rows.append({'user_id': u, 'support': pool[:k], 'query': query,
                                 'history_size': n, 'query_original_size': len(targets)})
            cases[cohort][str(k)] = rows
            audits[f'{cohort}/{k}'] = counts
    return cases, audits


def audit_dataset(dataset, plan, root=ROOT):
    dataset = Path(dataset)
    manifest = read(dataset / 'manifest.json')
    assert manifest['status'] in ('prepared', 'completed') and not manifest['serving_activation']
    assert manifest['dataset_id'] == plan['dataset_id'] and manifest['protocol_version'] == 'v1'
    assert read(dataset / 'config.json') == plan
    assert {p.relative_to(dataset).as_posix() for p in dataset.rglob('*') if p.is_file()} == set(manifest['files']) | {'manifest.json'}
    for name, expected in manifest['files'].items():
        path = (dataset / name).resolve()
        assert path.is_relative_to(dataset.resolve()) and sha(path) == expected, name
    for name, expected in plan['source']['pins'].items():
        assert sha(Path(root) / name) == expected
    source = read(Path(root) / 'experiments/final' / plan['source']['f1_run'] / 'spark/canonical.json')
    users = read(dataset / 'users.json')
    games = read(dataset / 'games.json')
    assert users == source['users'] and games == source['games']
    history = {u: [] for u in users}
    interactions = []
    with (dataset / 'interactions.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            assert row['positive'] is True and row['user_id'] in history
            history[row['user_id']].append(row['source_id'])
            interactions.append(row)
    assert interactions == source['interactions']
    games = {g['source_id']: g for g in games}
    summaries = {}
    for seed in plan['split_seeds']:
        base = dataset / f'contexts/seed{seed}'
        split = read(base / 'splits.json')
        ordered = sorted(users)
        random.Random(seed).shuffle(ordered)
        a, b = int(len(ordered) * .7), int(len(ordered) * .15)
        assert split == {'train': ordered[:a], 'validation': ordered[a:a+b], 'test': ordered[a+b:]}
        sets = {part: set(us) for part, us in split.items()}
        assert len(set.union(*sets.values())) == len(users)
        assert sum(map(len, sets.values())) == len(users)
        train_users = sorted(split['train'])
        train = {u: sorted(history[u]) for u in train_users}
        counts = Counter(i for items in train.values() for i in items)
        catalog = sorted(counts)
        assert read(base / 'catalog.json') == catalog
        assert read(base / 'train-users.json') == train_users
        assert read(base / 'train-histories.json') == train
        assert read(base / 'train-counts.json') == dict(counts)
        assert read(base / 'games.json') == [{'source_id': i, 'tags': games[i]['tags'], 'genres': games[i]['genres']} for i in catalog]
        matrix = sparse.load_npz(base / 'train-interactions.npz').tocsr()
        assert matrix.shape == (len(train_users), len(catalog)) and matrix.nnz == sum(counts.values())
        assert np.all(matrix.data == 1)
        assert matrix.has_canonical_format
        for row, u in enumerate(train_users):
            assert [catalog[i] for i in matrix.indices[matrix.indptr[row]:matrix.indptr[row+1]]] == train[u]
        np.testing.assert_array_equal(np.asarray(matrix.sum(axis=0)).ravel(), [counts[i] for i in catalog])
        all_cases = read(base / 'cases.json')
        summary = read(base / 'summary.json')
        candidates = read(base / 'candidates.json')
        assert candidates['mode'] == 'full catalog' and candidates['catalog_sha256'] == signature(catalog)
        case_count = 0
        for part in ('validation', 'test'):
            expected, audit = oracle_cases(split[part], history, set(catalog), seed)
            assert all_cases[part] == expected and summary['cohort_audits'][part] == audit
            common = all_cases[part]['common']
            assert [c['user_id'] for c in common['1']] == [c['user_id'] for c in common['3']] == [c['user_id'] for c in common['5']]
            assert common['5']
            for c1, c3, c5 in zip(common['1'], common['3'], common['5']):
                assert c1['support'] == c5['support'][:1] and c3['support'] == c5['support'][:3]
                assert c1['query'] == c3['query'] == c5['query']
            for cohort, levels in all_cases[part].items():
                for k, rows in levels.items():
                    descriptors = candidates['cases'][part][cohort][k]
                    assert len(rows) == len(descriptors)
                    for case, descriptor in zip(rows, descriptors):
                        support, query = set(case['support']), set(case['query'])
                        assert case['user_id'] in sets[part] and len(support) == int(k)
                        assert support.isdisjoint(query) and query
                        allowed = [i for i in catalog if i not in support]
                        assert query <= set(allowed)
                        assert descriptor == {'user_id': case['user_id'], 'excluded': case['support'],
                                              'count': len(allowed), 'ordered_sha256': hashlib.sha256('\n'.join(allowed).encode()).hexdigest()}
                        case_count += 1
        zero = read(base / 'zero-history.json')
        assert zero['support'] == zero['onboarding_tags'] == [] and zero['ranking_metrics'] == 'NOT RUN'
        assert zero['candidate_count'] == len(catalog)
        for part, us in split.items():
            assert zero['observed_counts_by_split'][part] == {
                'zero_positive_users': sum(not history[u] for u in us),
                'one_positive_users': sum(len(history[u]) == 1 for u in us)}
        assert summary['train_positive_pairs'] == matrix.nnz and summary['train_catalog_items'] == len(catalog)
        assert summary['split_users'] == {p: len(us) for p, us in split.items()}
        summaries[str(seed)] = {'train_users': len(train_users), 'catalog_items': len(catalog),
                                'train_pairs': matrix.nnz, 'case_descriptors_checked': case_count,
                                'cohorts': summary['cohort_audits'], 'train_matrix_bytes': summary['train_matrix_bytes']}
    return {'status': 'passed', 'dataset_id': plan['dataset_id'], 'users': len(users), 'items': len(games),
            'positive_pairs': len(interactions), 'seeds': summaries, 'checked_files': len(manifest['files']),
            'checks': ['exact F1 source projection', 'user-disjoint deterministic splits', 'train-only catalog/counts/CSR/metadata',
                       'independent support/query/catalog retention oracle', 'nested common 1/3/5',
                       'full candidates exclude only provided support', 'zero-history separate', 'hashes/types/schema']}
