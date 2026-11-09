"""Adversarial F2 context tests; these fixtures are synthetic, not Steam results."""
import hashlib
import pytest

from ml.data import split_users
from ml.final_context import (validate_compact, seed_payload, write_seed, candidate_ids,
                              candidate_hash, load_training_context, checked_file)
from scripts.f1_common import sha, save


def fixture():
    users = sorted(hashlib.sha256(f'synthetic:{n}'.encode()).hexdigest() for n in range(20))
    games = {str(i): {'source_id': str(i), 'title': f'Synthetic {i}', 'tags': ['shared'], 'genres': []}
             for i in range(1, 10)}
    history = {u: ['1', '2', '3', '4', '5', '6', '7'] for u in users}
    return users, games, history


def test_heldout_perturbation_cannot_change_train_corpus_or_csr():
    users, games, history = fixture()
    before = seed_payload(users, games, history, 42)
    heldout = split_users(users, 42)['validation'][0]
    history[heldout].append('8')
    games['8']['tags'] = ['QUERY_ONLY_TOKEN']
    after = seed_payload(users, games, history, 42)
    for key in ('catalog', 'train_users', 'train', 'counts', 'games'):
        assert before[key] == after[key]
    assert (before['matrix'] != after['matrix']).nnz == 0
    assert '8' not in after['catalog']
    assert all('QUERY_ONLY_TOKEN' not in g['tags'] for g in after['games'])


def test_nested_support_candidates_do_not_exclude_withheld_pool_or_query():
    users, games, history = fixture()
    payload = seed_payload(users, games, history, 42)
    c1 = payload['cases']['test']['common']['1'][0]
    c3 = payload['cases']['test']['common']['3'][0]
    c5 = payload['cases']['test']['common']['5'][0]
    assert c1['support'] == c5['support'][:1] and c3['support'] == c5['support'][:3]
    assert c1['query'] == c3['query'] == c5['query']
    allowed = candidate_ids(payload['catalog'], c1['support'])
    assert set(c5['support'][1:]) <= set(allowed) and set(c1['query']) <= set(allowed)
    assert not set(c1['support']) & set(allowed)
    assert candidate_hash(payload['catalog'], c1['support']) == candidate_hash(payload['catalog'], list(c1['support']))
    assert payload['cases']['test']['short_observed']['5'] == []
    assert payload['zero_history']['support'] == payload['zero_history']['onboarding_tags'] == []
    assert payload['zero_history']['ranking_metrics'] == 'NOT RUN'


def test_zero_positive_train_user_is_retained_as_empty_sparse_row():
    users, games, history = fixture()
    empty = split_users(users, 42)['train'][0]
    history[empty] = []
    payload = seed_payload(users, games, history, 42)
    row = payload['train_users'].index(empty)
    assert payload['matrix'].getrow(row).nnz == 0
    assert len(payload['train_users']) == 14 and payload['matrix'].nnz == 13 * 7


@pytest.mark.parametrize('fault', ['duplicate', 'numeric_label', 'invalid_date', 'unknown_user', 'forbidden_feature', 'row_budget'])
def test_compact_bridge_rejects_bad_data(fault):
    users, games, _ = fixture()
    g = games['1']
    value = {'users': users, 'games': [g], 'interactions': [
        {'user_id': users[0], 'source_id': '1', 'positive': True, 'posted_date': None}]}
    limits = {'max_users': 100, 'max_items': 100, 'max_interactions': 100}
    if fault == 'duplicate': value['interactions'] *= 2
    if fault == 'numeric_label': value['interactions'][0]['positive'] = 1
    if fault == 'invalid_date': value['interactions'][0]['posted_date'] = '2026-02-30'
    if fault == 'unknown_user': value['interactions'][0]['user_id'] = 'missing'
    if fault == 'forbidden_feature': g['review'] = 'query text'
    if fault == 'row_budget': limits['max_users'] = 1
    with pytest.raises(ValueError):
        validate_compact(value, limits)


def test_training_loader_returns_no_heldout_cases_and_refuses_tampering(tmp_path):
    users, games, history = fixture()
    write_seed(tmp_path / 'contexts/seed42', seed_payload(users, games, history, 42))
    save(tmp_path / 'manifest.json', {'status': 'completed', 'dataset_id': 'synthetic', 'protocol_version': 'v1',
        'files': {p.relative_to(tmp_path).as_posix(): sha(p) for p in tmp_path.rglob('*') if p.is_file()}})
    digest = sha(tmp_path / 'manifest.json')
    train = load_training_context(tmp_path, 42, digest)
    assert not ({'query', 'cases', 'test', 'validation'} & set(train))
    assert set(train['games']) == set(train['catalog'])
    assert all(set(g) == {'source_id', 'tags', 'genres'} for g in train['games'].values())
    save(tmp_path / 'contexts/seed42/train-histories.json', {})
    with pytest.raises(ValueError, match='hash'):
        load_training_context(tmp_path, 42, digest)
    with pytest.raises(ValueError, match='manifest hash'):
        load_training_context(tmp_path, 42, 'incorrect')


def test_reader_rejects_path_traversal_before_reading_outside(tmp_path):
    with pytest.raises(ValueError, match='Path/hash'):
        checked_file(tmp_path, '../private.json', 'x')
