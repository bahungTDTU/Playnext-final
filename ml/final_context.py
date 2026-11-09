"""Bounded F1-Parquet compact bridge and train-only F2 sparse context; no model fitting."""
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from scipy import sparse
from ml.data import split_users, make_cases
from scripts.f1_common import ROOT, sha, save, signature, safe_run_id


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def checked_file(base, relative, expected):
    path = (Path(base) / relative).resolve()
    if not path.is_relative_to(Path(base).resolve()) or sha(path) != expected:
        raise ValueError('Path/hash mismatch: ' + relative)
    return path


def validate_compact(value, limits):
    users, game_rows, rows = value['users'], value['games'], value['interactions']
    for data, key in ((users, 'max_users'), (game_rows, 'max_items'), (rows, 'max_interactions')):
        if not isinstance(data, list) or len(data) > limits[key]:
            raise ValueError('Compact row budget/type: ' + key)
    if any(not isinstance(u, str) for u in users):
        raise ValueError('Invalid pseudonymous user type')
    if users != sorted(set(users)) or any(not re.fullmatch(r'[0-9a-f]{64}', u) for u in users):
        raise ValueError('Invalid/duplicate/unsorted pseudonymous user ID')
    games = {}
    for g in game_rows:
        item = g['source_id']
        if not isinstance(item, str) or not re.fullmatch(r'[0-9]+', item) or item in games:
            raise ValueError('Invalid/duplicate item ID')
        if set(g) != {'source_id', 'title', 'tags', 'genres'}:
            raise ValueError('Unexpected metadata feature field')
        if not isinstance(g['title'], str) or any(not isinstance(g[field], list) or
                any(not isinstance(t, str) for t in g[field]) for field in ('tags', 'genres')):
            raise ValueError('Invalid metadata types')
        games[item] = g
    histories = {u: [] for u in users}
    pairs = set()
    for row in rows:
        pair = row['user_id'], row['source_id']
        if (pair in pairs or pair[0] not in histories or pair[1] not in games or
                row['positive'] is not True or set(row) != {'user_id', 'source_id', 'positive', 'posted_date'}):
            raise ValueError('Invalid/duplicate compact positive pair')
        if row['posted_date'] is not None:
            date.fromisoformat(row['posted_date'])
        pairs.add(pair)
        histories[pair[0]].append(pair[1])
    if {i for _, i in pairs} != set(games):
        raise ValueError('Compact item set differs from joined interactions')
    histories = {u: sorted(items) for u, items in histories.items()}
    return users, games, histories


def load_f1_compact(plan, root=ROOT):
    source = plan['source']
    for relative, expected in source['pins'].items():
        checked_file(root, relative, expected)
    report = Path(root) / 'experiments/final' / safe_run_id(source['f1_run'])
    manifest = read(report / 'manifest.json')
    if manifest['status'] != 'completed' or manifest['serving_activation']:
        raise ValueError('F1 source is not an accepted offline output')
    output = Path(root) / manifest['output']
    if not output.resolve().is_relative_to(Path(root).resolve()):
        raise ValueError('F1 output path escaped workspace')
    for name, expected in manifest['outputs'].items():
        checked_file(output, name, expected)
    path = report / 'spark/canonical.json'
    if path.stat().st_size > source['max_compact_bytes']:
        raise ValueError('Compact byte budget exceeded before JSON allocation')
    value = read(path)
    users, games, histories = validate_compact(value, source)
    etl = read(report / 'spark/etl.json')
    if (etl['tables']['users']['rows'] != len(users) or etl['tables']['games']['rows'] != len(games) or
            etl['tables']['interactions']['rows'] != len(value['interactions'])):
        raise ValueError('F1 persisted Parquet count mismatch')
    return value, users, games, histories


def candidate_ids(catalog, support):
    """Full common catalog minus provided support, independent of any query/user ID."""
    blocked = set(support)
    return [item for item in catalog if item not in blocked]


def candidate_hash(catalog, support):
    return hashlib.sha256('\n'.join(candidate_ids(catalog, support)).encode('utf-8')).hexdigest()


def seed_payload(users, games, histories, seed):
    split = split_users(users, seed)
    train_users = sorted(split['train'])
    train = {u: list(histories[u]) for u in train_users}
    catalog = sorted({i for items in train.values() for i in items})
    if not catalog:
        raise ValueError('Empty training catalog')
    index = {i: n for n, i in enumerate(catalog)}
    row_ids, cols = [], []
    for row, u in enumerate(train_users):
        for item in train[u]:
            row_ids.append(row)
            cols.append(index[item])
    matrix = sparse.csr_matrix((np.ones(len(row_ids), dtype=np.float64), (row_ids, cols)),
                              shape=(len(train_users), len(catalog)))
    counts = Counter(i for items in train.values() for i in items)
    cases, audits = {}, {}
    for part in ('validation', 'test'):
        cases[part], audits[part] = make_cases(split[part], histories, catalog, seed)
        if not cases[part]['common']['5']:
            raise ValueError('Empty common cohort; preserve failure, do not change users/seed')
    candidates = {'mode': 'full catalog', 'catalog_sha256': signature(catalog),
                  'exclude': 'provided support only', 'tie_break': 'lexicographic source_id', 'cases': {}}
    for part, cohorts in cases.items():
        candidates['cases'][part] = {}
        for cohort, levels in cohorts.items():
            candidates['cases'][part][cohort] = {}
            for k, records in levels.items():
                candidates['cases'][part][cohort][k] = [
                    {'user_id': c['user_id'], 'excluded': c['support'],
                     'count': len(catalog) - len(c['support']),
                     'ordered_sha256': candidate_hash(catalog, c['support'])} for c in records]
    feature_games = [{'source_id': i, 'tags': games[i]['tags'], 'genres': games[i]['genres']} for i in catalog]
    zero = {'policy': 'Empty support fallback only; no query-derived tags or personalized ranking claim',
            'support': [], 'onboarding_tags': [], 'candidate_count': len(catalog),
            'candidate_sha256': candidate_hash(catalog, []), 'ranking_metrics': 'NOT RUN',
            'observed_counts_by_split': {part: {'zero_positive_users': sum(not histories[u] for u in us),
                                               'one_positive_users': sum(len(histories[u]) == 1 for u in us)}
                                         for part, us in split.items()}}
    summary = {'seed': seed, 'split_users': {p: len(v) for p, v in split.items()},
               'train_positive_pairs': matrix.nnz, 'train_catalog_items': len(catalog),
               'train_matrix_shape': list(matrix.shape),
               'train_matrix_bytes': matrix.data.nbytes + matrix.indices.nbytes + matrix.indptr.nbytes,
               'train_sparsity': 1 - matrix.nnz / (matrix.shape[0] * matrix.shape[1]),
               'history_histogram_by_split': {p: dict(sorted(Counter(len(histories[u]) for u in us).items()))
                                              for p, us in split.items()},
               'metadata_coverage': {field: sum(bool(games[i][field]) for i in catalog) for field in ('tags', 'genres')},
               'cohort_audits': audits}
    return {'split': split, 'train_users': train_users, 'train': train, 'catalog': catalog,
            'matrix': matrix, 'counts': dict(counts), 'games': feature_games,
            'cases': cases, 'candidates': candidates, 'zero_history': zero, 'summary': summary}


def write_seed(directory, payload):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    names = {'splits': 'split', 'train-users': 'train_users', 'train-histories': 'train',
             'catalog': 'catalog', 'games': 'games', 'train-counts': 'counts',
             'cases': 'cases', 'candidates': 'candidates', 'zero-history': 'zero_history', 'summary': 'summary'}
    for name, key in names.items():
        save(directory / (name + '.json'), payload[key])
    sparse.save_npz(directory / 'train-interactions.npz', payload['matrix'])


def load_training_context(dataset, seed, expected_manifest_sha256):
    """F3 training boundary: reads train-only files; does not return held-out IDs/cases."""
    dataset = Path(dataset)
    if sha(dataset / 'manifest.json') != expected_manifest_sha256:
        raise ValueError('Accepted dataset manifest hash mismatch')
    manifest = read(dataset / 'manifest.json')
    if manifest['status'] != 'completed':
        raise ValueError('Dataset not published/accepted')
    prefix = f'contexts/seed{seed}/'
    requested = ('catalog.json', 'train-users.json', 'train-histories.json', 'games.json',
                 'train-counts.json', 'train-interactions.npz')
    paths = {name: checked_file(dataset, prefix + name, manifest['files'][prefix + name]) for name in requested}
    catalog, train_users = read(paths['catalog.json']), read(paths['train-users.json'])
    train = read(paths['train-histories.json'])
    games = {g['source_id']: g for g in read(paths['games.json'])}
    matrix = sparse.load_npz(paths['train-interactions.npz']).tocsr()
    if (catalog != sorted(set(catalog)) or train_users != sorted(train) or set(games) != set(catalog) or
            matrix.shape != (len(train_users), len(catalog))):
        raise ValueError('Training context contract mismatch')
    return {'dataset_id': manifest['dataset_id'], 'protocol_version': manifest['protocol_version'],
            'seed': seed, 'catalog': catalog, 'train_users': train_users, 'train_histories': train,
            'games': games, 'interactions': matrix, 'train_counts': read(paths['train-counts.json'])}


def load_evaluation_cases(dataset, seed, part, expected_manifest_sha256):
    if part not in ('validation', 'test'):
        raise ValueError('Evaluation partition must be validation/test')
    dataset = Path(dataset)
    if sha(dataset / 'manifest.json') != expected_manifest_sha256:
        raise ValueError('Accepted dataset manifest hash mismatch')
    manifest = read(dataset / 'manifest.json')
    if manifest['status'] != 'completed':
        raise ValueError('Dataset not published')
    name = f'contexts/seed{seed}/cases.json'
    return read(checked_file(dataset, name, manifest['files'][name]))[part]
