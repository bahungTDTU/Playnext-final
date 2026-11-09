"""Synthetic end-to-end F3 boundary/replay tests; no Steam data or encoder needed."""
from copy import deepcopy
from pathlib import Path
import numpy as np
import pytest
from scipy import sparse
from ml import run_f3 as worker
from scripts import audit_f3
from scripts.f3_common import lock_all, require_lock
from scripts.f1_common import ROOT, sha
from scripts.prepare_f3 import read, write_new


def setup_run(tmp_path, monkeypatch):
    plan = deepcopy(read(ROOT / 'configs/final/f3.json'))
    grid = plan['search']['advanced']
    grid.update(neighbors_grid=[2], alpha_grid=[.5], adaptive_a_grid=[1.], mmr_lambda_grid=[1.], mmr_pool_size=10)
    grid['bpr'].update(dimensions=[4], regularizations=[.1], epochs=[1], fold_epochs=2)
    plan['search']['semantic']['alpha_grid'] = [.5]
    plan['search']['association'].update(min_count_grid=[1], min_confidence_grid=[.1])
    plan['trial_counts_per_seed'] = {k: 1 for k in plan['trial_counts_per_seed']}
    plan['bootstrap']['resamples'] = 100
    catalog = list(map(str, range(1, 9)))
    games = {i: {'source_id': i, 'tags': ['shared', 'tag'+i], 'genres': ['test']} for i in catalog}
    train = {str(u): [i for j, i in enumerate(catalog) if j != u % len(catalog)] for u in range(12)}
    base = worker.Baselines().fit(train, games, 2)
    ctx = {'catalog': catalog, 'train_users': sorted(train), 'train_histories': train,
           'games': games, 'interactions': base.interactions, 'train_counts': {i: int(base.popularity[base.index[i]]) for i in catalog}}
    calls = []
    def cases(dataset, seed, part, pin):
        calls.append(part)
        common = {str(k): [{'user_id': part+'-one', 'support': catalog[:k], 'query': catalog[5:]}] for k in (1,3,5)}
        return {'common': common, 'short_observed': {'1': [], '3': [], '5': []}}
    def encode(texts, path, config):
        return np.eye(len(texts), 384, dtype=np.float32), {'items': len(texts), 'dimension': 384}
    monkeypatch.setattr(worker, 'context', lambda plan, seed: (tmp_path, 'synthetic', ctx))
    monkeypatch.setattr(worker, 'load_evaluation_cases', cases)
    monkeypatch.setattr(worker, 'encode', encode)
    monkeypatch.setattr(audit_f3, 'context', lambda plan, seed: (tmp_path, 'synthetic', ctx))
    monkeypatch.setattr(audit_f3, 'load_evaluation_cases', cases)
    monkeypatch.setattr(audit_f3, 'encode', encode)
    write_new(tmp_path / 'plan.json', plan)
    write_new(tmp_path / 'execution.json', {'source_pins': {}, 'plan_sha256': sha(tmp_path / 'plan.json')})
    return plan, calls


def test_all_seed_lock_evaluation_and_independent_replay(tmp_path, monkeypatch):
    plan, calls = setup_run(tmp_path, monkeypatch)
    with pytest.raises(FileNotFoundError): worker.evaluate_seed(tmp_path, 42, plan)
    for seed in plan['seeds']:
        worker.train(tmp_path, seed, plan)
        if seed != 44:
            with pytest.raises(FileNotFoundError): lock_all(tmp_path, plan)
    assert calls == ['validation'] * 3
    lock_all(tmp_path, plan)
    with pytest.raises(FileExistsError): lock_all(tmp_path, plan)
    for seed in plan['seeds']:
        worker.evaluate_seed(tmp_path, seed, plan)
        result = audit_f3.audit_seed(tmp_path, seed, plan)
        assert result['predictions'] == 60 and result['metric_rows'] == 120
        assert result['rankings_replayed_exact'] and result['encoder_replay_exact']
    with pytest.raises(FileExistsError): worker.train(tmp_path, 42, plan)
    target = tmp_path / 'seed43/train/selection.json'
    target.write_text('{}')
    with pytest.raises(ValueError): require_lock(tmp_path, plan)


def test_lock_rejects_early_evaluation_directory(tmp_path, monkeypatch):
    plan, _ = setup_run(tmp_path, monkeypatch)
    worker.train(tmp_path, 42, plan)
    (tmp_path / 'seed42/evaluation').mkdir()
    with pytest.raises(ValueError, match='before all-seed lock'): lock_all(tmp_path, plan)


def test_metric_oracle_hand_calculation():
    recall, ndcg = audit_f3.metric_oracle(['a', 'b', 'c'], ['a', 'c', 'd'])
    assert recall == pytest.approx(2/3)
    assert ndcg == pytest.approx(1.5 / (1 + 1/np.log2(3) + .5))
    assert audit_f3.metric_oracle([], []) == (0., 0.)


def test_empty_cohort_keeps_unmeasured_metrics():
    base = worker.Baselines().fit({'u': ['1']}, {'1': {'tags': ['x'], 'genres': []}}, 1)
    result = audit_f3.aggregate_oracle([], base)
    assert result['users'] == 0 and result['recall_at_10'] is None and result['ild'] is None


@pytest.mark.parametrize('change', ['threshold', 'seed', 'cap', 'resource'])
def test_capacity_revision_cannot_change_experiment(change):
    from scripts.f3_common import validate_plan
    plan = deepcopy(read(ROOT / 'configs/final/f3-r2.json'))
    assert validate_plan(plan)['capacity_revision']['search_grid_unchanged']
    if change == 'threshold': plan['search']['association']['min_count_grid'] = [10]
    if change == 'seed': plan['seeds'] = [42]
    if change == 'cap': plan['search']['association']['max_candidates'] = 300001
    if change == 'resource': plan['budgets']['ram_available_min_gib_before_launch'] = 1
    with pytest.raises(ValueError): validate_plan(plan)
