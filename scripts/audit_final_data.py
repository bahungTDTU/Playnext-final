"""F0 source audit only: complete V1 source plus a bounded V2 schema prefix.

No training, tuning, splitting or model activation. Private raw identities/text
stay in the raw files; reports contain aggregates and field types only.
"""
import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import time
import zlib

import psutil
from scripts.survey_data import ROOT, digest, read_records, source_id, survey, write_json


def prefix_records(path, max_compressed=1048576, max_expanded=33554432):
    """Decode complete newline records only; a prefix is never a full gzip file."""
    if path.stat().st_size > max_compressed:
        raise ValueError('Compressed prefix exceeds the F0 ceiling')
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    payload = decoder.decompress(path.read_bytes(), max_expanded + 1)
    if len(payload) > max_expanded or decoder.unconsumed_tail:
        raise ValueError('Expanded prefix exceeds the F0 ceiling')
    complete, _, tail = payload.rpartition(b'\n')
    rows = []
    for number, line in enumerate(complete.splitlines(), 1):
        try:
            row = ast.literal_eval(line.decode('utf-8'))
            if not isinstance(row, dict):
                raise ValueError('not a dictionary')
        except (ValueError, SyntaxError, UnicodeError) as exc:
            raise ValueError(f'Invalid complete V2 record at line {number}') from exc
        rows.append(row)
    return rows, {'compressed_bytes_read': path.stat().st_size,
                  'expanded_prefix_bytes': len(payload), 'discarded_trailing_bytes': len(tail),
                  'gzip_eof': decoder.eof, 'full_histories_verified': False}


def shape_counts(rows):
    fields, types = Counter(), defaultdict(Counter)
    count = 0
    for row in rows:
        count += 1
        fields.update(row.keys())
        for field, value in row.items():
            types[field][type(value).__name__] += 1
    return {'records': count, 'fields': dict(fields),
            'types': {key: dict(value) for key, value in types.items()}}


def expanded_size(path):
    # EOF verifies the full local gzip CRC too. Keep at most 64 KiB in memory.
    size = 0
    with gzip.open(path, 'rb') as handle:
        while block := handle.read(65536):
            size += len(block)
    return size


def audit(output, prefix):
    output = output.resolve()
    if not output.is_relative_to(ROOT) or (output/'data-audit.json').exists():
        raise ValueError('Use a new report namespace inside the project root')
    started = time.perf_counter()
    config = json.loads((ROOT/'configs/m1-data.json').read_text(encoding='utf-8'))
    config.update(schema_version='f0-probe.1', seed=104, sample_users=5000,
                  output=(output/'v1-survey').relative_to(ROOT).as_posix(),
                  processed=(Path('data/processed/final/f0')/output.name).as_posix())
    if (ROOT/config['processed']).exists():
        raise ValueError('F0 sample already exists; do not overwrite it')
    write_json(output/'data-probe-config.json', config)
    reference = survey(config)  # The existing, pinned V1 label/dedup/join policy.
    reference['scope'] = 'F0 source quality and complete-user sample; not a final dataset or ranking evaluation'
    write_json(output/'v1-survey/survey.json', reference)
    metadata = list(read_records(ROOT/config['metadata']))
    metadata_ids = {source_id(row.get('id')) for row in metadata} - {None}
    reviews = list(read_records(ROOT/config['reviews']))
    metadata_shapes = shape_counts(metadata)
    review_shapes = shape_counts(review for row in reviews for review in row['reviews'])
    sizes = {name: {'compressed_bytes': (ROOT/config[name]).stat().st_size,
                    'expanded_bytes': expanded_size(ROOT/config[name]),
                    'sha256': digest(ROOT/config[name])} for name in ('reviews', 'metadata')}
    v2_rows, prefix_info = prefix_records(prefix)
    shape = shape_counts(v2_rows)
    labels = Counter(type(row.get('recommend')).__name__ for row in v2_rows)
    items = [source_id(row.get('product_id')) for row in v2_rows]
    valid_items = [item for item in items if item is not None]
    # Source username is inspected only in memory; never exported as a value.
    users = {row['username'] for row in v2_rows if isinstance(row.get('username'), str)}
    dates = 0
    for row in v2_rows:
        try:
            datetime.strptime(row.get('date', ''), '%Y-%m-%d')
            dates += 1
        except (ValueError, TypeError):
            pass
    report = {'status': 'passed', 'measured_at_utc': datetime.now(timezone.utc).isoformat(),
              'scope': 'F0 audit; no model metrics, no new evaluation split',
              'source_sizes': sizes, 'v1_counts': reference,
              'schemas': {'metadata_v2': metadata_shapes, 'reviews_v1': review_shapes},
              'metadata_description_nonempty_rows': sum(bool(row.get('description') or row.get('descriptions')) for row in metadata),
              'v2_prefix': {**prefix_info, 'sha256': digest(prefix),
                  'source_url': 'https://cseweb.ucsd.edu/~wckang/steam_reviews.json.gz',
                  'scope': 'biased source prefix for schema inspection only; not a user sample',
                  'schema': shape, 'observed_unique_users': len(users),
                  'observed_unique_items': len(set(valid_items)),
                  'valid_product_id_rows': len(valid_items),
                  'joined_metadata_rows': sum(item in metadata_ids for item in valid_items),
                  'recommend_type_counts': dict(labels), 'complete_iso_review_dates': dates,
                  'label_gate': 'pass only if recommend is a boolean; absence cannot be inferred from text/early_access',
                  'eligible_for_v1_positive_policy': bool(v2_rows) and all(type(row.get('recommend')) is bool for row in v2_rows)},
              'local_sample': {'config': config, 'full_selected_user_histories': True,
                  'full_negative_observations_audited': True,
                  'materialized_rows': 'cleaned joined positive pairs only, like V1',
                  'manifest': (output/'v1-survey/manifest.json').relative_to(ROOT).as_posix()},
              'elapsed_seconds': time.perf_counter()-started,
              'process_peak_working_set_bytes': getattr(psutil.Process().memory_info(), 'peak_wset', None),
              'memory_scope': 'this Python process only; not Spark/JVM or an isolated per-model peak',
              'limits': ['Full V2 decompressed size/counts/cohorts are not measured.',
                         'Prefix counts do not estimate total users/items or sparse-history cohorts.',
                         'License redistribution not established; raw/text remain local.',
                         'Sampling seed104 is independent of split/training seeds42/43/44.']}
    write_json(output/'data-audit.json', report)
    print(json.dumps({'report': str(output.relative_to(ROOT)), 'v1_sample': reference['sample'],
                      'v2_prefix_rows': len(v2_rows), 'v2_positive_policy_gate': report['v2_prefix']['eligible_for_v1_positive_policy']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--v2-prefix', type=Path, required=True)
    args = parser.parse_args()
    audit(args.output, args.v2_prefix)
