"""Synthetic hostile/truncated input fixtures; these are not research data."""
import gzip
import pytest
from scripts.audit_final_data import prefix_records


def test_prefix_keeps_complete_rows_and_does_not_invent_history(tmp_path):
    path = tmp_path/'source.prefix'
    path.write_bytes(gzip.compress(b"{'product_id': '10', 'early_access': False}\n{'product_id': '20'"))
    rows, info = prefix_records(path)
    assert rows == [{'product_id': '10', 'early_access': False}]
    assert 'recommend' not in rows[0]
    assert info['discarded_trailing_bytes'] == len(b"{'product_id': '20'")
    assert not info['full_histories_verified']


def test_prefix_refuses_executable_literal(tmp_path):
    path = tmp_path/'hostile.prefix'
    path.write_bytes(gzip.compress(b"__import__('os').getcwd()\n"))
    with pytest.raises(ValueError, match='Invalid complete V2 record'):
        prefix_records(path)


def test_prefix_enforces_compressed_and_expanded_budgets(tmp_path):
    path = tmp_path/'bomb.prefix'
    path.write_bytes(gzip.compress(b'X'*10000))
    with pytest.raises(ValueError, match='Compressed prefix exceeds'):
        prefix_records(path, max_compressed=1)
    with pytest.raises(ValueError, match='Expanded prefix exceeds'):
        prefix_records(path, max_expanded=100)
