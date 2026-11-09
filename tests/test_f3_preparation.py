"""Synthetic fail-closed preparation tests; not recommender quality evidence."""
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest
from scripts import resource_preflight
from scripts.prepare_f3 import resource_gate, checked, write_new, prepare
from scripts.f1_common import sha


BUDGET = {'preflight_max_age_seconds': 60, 'ram_available_min_gib_before_launch': 2,
          'disk_free_min_gib': 8}


def test_pdh_failure_is_missing_not_zero_swap(monkeypatch):
    def unavailable():
        raise RuntimeError('PDH disabled')
    monkeypatch.setattr(resource_preflight.psutil, 'swap_memory', unavailable)
    assert resource_preflight.swap_observation() == {'swap_used_gib': None, 'swap_unavailable': 'PDH disabled'}


def test_swap_measurement_keeps_real_value(monkeypatch):
    monkeypatch.setattr(resource_preflight.psutil, 'swap_memory', lambda: SimpleNamespace(used=2**30))
    assert resource_preflight.swap_observation() == {'swap_used_gib': 1.0}


@pytest.mark.parametrize('fault', ['ram', 'disk', 'stale', 'future', 'missing', 'nan', 'none', 'few'])
def test_gate_rejects_unsafe_or_unknown_samples(fault):
    at = datetime.now(timezone.utc)
    rows = [dict(at_utc=at.isoformat(), ram_available_gib=3, disk_free_gib=10) for _ in range(3)]
    assert resource_gate(rows, BUDGET, at)['passed']
    if fault == 'ram': rows[1]['ram_available_gib'] = 1.99
    if fault == 'disk': rows[1]['disk_free_gib'] = 7.99
    if fault == 'stale': rows[1]['at_utc'] = (at - timedelta(seconds=61)).isoformat()
    if fault == 'future': rows[1]['at_utc'] = (at + timedelta(seconds=1)).isoformat()
    if fault == 'missing': del rows[1]['ram_available_gib']
    if fault == 'nan': rows[1]['ram_available_gib'] = float('nan')
    if fault == 'none': rows[1]['ram_available_gib'] = None
    if fault == 'few': rows.pop()
    assert not resource_gate(rows, BUDGET, at)['passed']


def test_hash_tamper_and_path_escape_rejected(tmp_path):
    root = tmp_path / 'workspace'
    root.mkdir()
    file = root / 'input.json'
    write_new(file, {'value': 1})
    expected = sha(file)
    assert checked(root, 'input.json', expected) == file
    file.write_text('tampered')
    with pytest.raises(ValueError): checked(root, 'input.json', expected)
    outside = tmp_path / 'outside.json'
    outside.write_text('outside')
    with pytest.raises(ValueError): checked(root, '../outside.json', sha(outside))


def test_receipts_cannot_overwrite_or_escape(tmp_path):
    output = tmp_path / 'output/final/f3/attempt'
    output.mkdir(parents=True)
    with pytest.raises(FileExistsError): prepare(tmp_path / 'missing.json', output, tmp_path)
    with pytest.raises(ValueError): prepare(tmp_path / 'missing.json', tmp_path / 'outside', tmp_path)
    file = output / 'receipt.json'
    write_new(file, {'value': 1})
    with pytest.raises(FileExistsError): write_new(file, {'value': 2})
    assert '1' in file.read_text()


@pytest.mark.parametrize('fault', ['acceptance', 'replay', 'payload', 'budget', 'unpinned', 'grid'])
def test_input_contract_rejects_invalid_provenance_or_search(monkeypatch, fault):
    # Synthetic manifests test validation logic; hash enforcement has its own test above.
    from copy import deepcopy
    from scripts import prepare_f3 as module
    from scripts.f1_common import ROOT
    plan = deepcopy(module.read(ROOT / 'configs/final/f3.json'))
    source = plan['source']
    manifest_key = source['dataset'] + '/manifest.json'
    payload_key = source['dataset'] + '/payload.json'
    verification = {'status': 'passed', 'replay_payload_hashes_exact': True}
    evidence = {manifest_key: plan['pins'][manifest_key], payload_key: 'fixture-hash'}
    manifest = {'status': 'completed', 'dataset_id': source['dataset_id'],
                'protocol_version': 'v1', 'files': {'payload.json': 'fixture-hash'}}
    replacements = {source['acceptance']: verification, source['acceptance_manifest']: {'evidence': evidence},
                    manifest_key: manifest}
    real_read = module.read
    def synthetic_read(path):
        key = path.relative_to(ROOT).as_posix()
        return replacements[key] if key in replacements else real_read(path)
    monkeypatch.setattr(module, 'read', synthetic_read)
    monkeypatch.setattr(module, 'checked', lambda root, relative, expected: root / relative)
    assert module.inspect_inputs(plan)['total_selection_trials'] == 114
    if fault == 'acceptance': verification['status'] = 'failed'
    if fault == 'replay': verification['replay_payload_hashes_exact'] = False
    if fault == 'payload': evidence[payload_key] = 'different'
    if fault == 'budget': plan['trial_counts_per_seed']['bpr'] = 1
    if fault == 'unpinned': del plan['pins'][source['acceptance']]
    if fault == 'grid': plan['search']['advanced']['neighbors_grid'] = [1]
    with pytest.raises(ValueError): module.inspect_inputs(plan)
