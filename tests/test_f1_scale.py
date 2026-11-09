"""Stage-selection and platform-memory gates, separate from historic S fixtures."""
import json
from pathlib import Path
import pytest
from scripts import convert_f1
from scripts.f1_common import verify_conversion, chunks_rows
from scripts.f1_linux_monitor import cgroup_memory
from tests.test_f1 import fixture


def test_stage_sampling_retains_all_observations_before_cleaning(tmp_path, monkeypatch):
    monkeypatch.setattr(convert_f1, 'ROOT', tmp_path)
    plan = fixture(tmp_path)
    plan['source']['sizes_users'] = {'S': 1, 'M': 2, 'L': 3}
    plan['source']['active_stage'] = 'M'
    convert_f1.convert(plan, tmp_path / 'M')
    m = verify_conversion(tmp_path / 'M')
    assert m['sampling_stage'] == 'M' and m['selected_users'] == 2
    reviews = list(chunks_rows(tmp_path / 'M', m, 'reviews'))
    assert len(reviews) == 11
    assert sum(r['recommend'] is False for r in reviews) == 2
    assert plan['source']['sizes_users']['S'] == 1
    plan['source']['active_stage'] = 'L'
    convert_f1.convert(plan, tmp_path / 'L')
    assert verify_conversion(tmp_path / 'L')['selected_users'] == 3


def test_invalid_stage_and_count_do_not_create_namespace(tmp_path):
    plan = {'source': {'active_stage': 'XL', 'sizes_users': {'S': 1}}}
    destination = tmp_path / 'bad'
    with pytest.raises(ValueError, match='stage'):
        convert_f1.convert(plan, destination)
    assert not destination.exists()
    plan['source'].update(active_stage='S', sizes_users={'S': True})
    with pytest.raises(ValueError, match='positive integer'):
        convert_f1.convert(plan, destination)
    assert not destination.exists()


def test_cgroup_v1_v2_and_unavailable_are_distinct(tmp_path):
    assert cgroup_memory(tmp_path)['cgroup_peak_bytes'] is None
    memory = tmp_path / 'memory'
    memory.mkdir()
    for name, value in [('usage_in_bytes', 10), ('max_usage_in_bytes', 20), ('limit_in_bytes', 100)]:
        (memory / ('memory.' + name)).write_text(str(value))
    v1 = cgroup_memory(tmp_path)
    assert v1['cgroup_version'] == 1 and v1['cgroup_peak_bytes'] == 20 and v1['cgroup_limit_bytes'] == 100
    for name, value in [('memory.current', '30'), ('memory.peak', '40'), ('memory.max', 'max')]:
        (tmp_path / name).write_text(value)
    v2 = cgroup_memory(tmp_path)
    assert v2['cgroup_version'] == 2 and v2['cgroup_peak_bytes'] == 40 and v2['cgroup_limit_bytes'] is None
