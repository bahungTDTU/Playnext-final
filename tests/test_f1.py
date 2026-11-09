"""Adversarial literal/projection/checkpoint tests; real Spark parity is a separate gate."""
import gzip
import json
from pathlib import Path
import pytest
from scripts import convert_f1
from scripts.f1_common import sha, verify_conversion
from scripts.reference_f1 import reference


def fixture(root):
    metadata = [{'id': '1', 'title': 'First', 'tags': ['Action'], 'genres': ['Indie']},
                {'id': '1', 'title': 'Wrong duplicate', 'tags': ['Wrong']},
                {'id': 2, 'app_name': 'Fallback', 'tags': None},
                {'id': None}, {'id': '٣'}]
    reviews = [
        {'user_id': 'a', 'reviews': [
            {'item_id': ' 1 ', 'recommend': True, 'posted': 'Posted November 5, 2011.'},
            {'item_id': 1, 'recommend': True, 'posted': 'Posted November 4, 2011.'},
            {'item_id': '2', 'recommend': True}, {'item_id': '2', 'recommend': False},
            {'item_id': '9', 'recommend': True}, {'item_id': True, 'recommend': True},
            {'item_id': '1', 'recommend': 1}]},
        {'user_id': 'b', 'reviews': []},
        {'user_id': 'c', 'reviews': [{'item_id': '2', 'recommend': True, 'posted': 'Posted November 5.'},
                                    {'item_id': '1', 'recommend': False}]},
        {'user_id': 'a', 'reviews': [{'item_id': '1', 'recommend': True, 'posted': 'Posted February 30, 2011.'}]},
        {'user_id': None, 'reviews': [{'item_id': '1', 'recommend': True}]}]
    for kind, rows in [('metadata', metadata), ('reviews', reviews)]:
        with gzip.open(root / f'{kind}.gz', 'wt', encoding='utf-8') as f:
            for row in rows:
                f.write(repr(row) + '\n')
    return {'source': {'metadata': 'metadata.gz', 'reviews': 'reviews.gz',
                       'sha256': {k: sha(root / f'{k}.gz') for k in ('metadata', 'reviews')},
                       'sampling_seed': 104, 'sizes_users': {'S': 3}},
            'budgets': {'max_literal_line_bytes': 1048576, 'max_jsonl_chunk_bytes': 1024 * 1024,
                        'conversion_chunk_rows': 2}}


def test_safe_literal_and_line_budget(tmp_path):
    from scripts.f1_common import literal_rows
    p = tmp_path / 'bad.gz'
    with gzip.open(p, 'wt') as f:
        f.write("__import__('os').getcwd()\n")
    with pytest.raises(ValueError, match='invalid literal'):
        list(literal_rows(p, 1024))
    with pytest.raises(ValueError, match='budget'):
        list(literal_rows(p, 5))


def test_reference_conflicts_nulls_first_metadata_and_retained_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(convert_f1, 'ROOT', tmp_path)
    plan = fixture(tmp_path)
    convert_f1.convert(plan, tmp_path / 'converted')
    reference(tmp_path / 'converted', tmp_path / 'oracle.json')
    oracle = json.loads((tmp_path / 'oracle.json').read_text())
    assert len(oracle['users']) == 3
    assert len(oracle['interactions']) == 2
    assert oracle['games'][0]['title'] == 'First'
    assert oracle['games'][1]['title'] == 'Fallback'
    assert sorted(r['posted_date'] or '' for r in oracle['interactions']) == ['', '2011-11-04']
    assert oracle['quality']['conflicting_pairs_removed'] == 1
    assert oracle['quality']['invalid_label'] == 1
    assert oracle['quality']['invalid_item_id'] == 1
    assert oracle['quality']['positive_pairs_without_metadata'] == 1
    assert oracle['history_histogram'] == {'0': 1, '1': 2}


def test_checkpoint_resume_and_tamper_rejection(tmp_path, monkeypatch):
    monkeypatch.setattr(convert_f1, 'ROOT', tmp_path)
    plan = fixture(tmp_path)
    dest = tmp_path / 'converted'
    with pytest.raises(convert_f1.ControlledStop):
        convert_f1.convert(plan, dest, stop_after_chunks=2)
    before = verify_conversion(dest)
    assert before['status'] == 'interrupted'
    result = convert_f1.convert(plan, dest)
    assert result['reused_chunks'] == 2
    assert verify_conversion(dest)['status'] == 'completed'
    reuse = convert_f1.convert(plan, dest)
    assert reuse['new_chunks'] == 0
    changed = json.loads(json.dumps(plan))
    changed['source']['sampling_seed'] = 999
    with pytest.raises(ValueError, match='fingerprint'):
        convert_f1.convert(changed, dest)
    chunk = dest / before['chunks']['metadata'][0]['path']
    chunk.write_text('{}\n')
    with pytest.raises(ValueError, match='hash/size'):
        verify_conversion(dest)


def test_parity_rejects_one_changed_label_and_missing_key(tmp_path):
    from scripts.run_f1 import compare
    a = {'users': ['a'], 'games': [], 'interactions': [{'positive': True}]}
    ref = tmp_path / 'reference.json'
    out = tmp_path / 'spark.json'
    ref.write_text(json.dumps(a))
    a['interactions'][0]['positive'] = False
    out.write_text(json.dumps(a))
    result = compare(ref, out)
    assert result['status'] == 'failed'
    assert result['exact']['interactions'] is False
    del a['games']
    out.write_text(json.dumps(a))
    assert compare(ref, out)['exact']['keys'] is False


def test_run_id_rejects_traversal():
    from scripts.f1_common import safe_run_id
    for value in ('../old', 'f1-../../old', 'f1-x/y', 'F1-test'):
        with pytest.raises(ValueError):
            safe_run_id(value)
