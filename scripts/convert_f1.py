"""Streaming literal gzip -> bounded typed JSONL chunks; crash-safe checkpoint."""
import argparse
import json
from pathlib import Path
import random
import time
from scripts.f1_common import ROOT, literal_rows, sha, signature, save, now, verify_conversion


class ControlledStop(RuntimeError):
    pass


def id_cell(value):
    # Normalization/filtering stays in Spark/reference, including whitespace/non-ASCII.
    return str(value) if type(value) in (str, int) else None


def text_cell(value):
    return value if isinstance(value, str) else None


def features(value):
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
        raise ValueError('tags/genres must be a list of strings or null')
    return value


def project(kind, path, budget):
    for index, row, _ in literal_rows(path, budget):
        if kind == 'metadata':
            yield {'row_index': index, 'source_id': id_cell(row.get('id')),
                   'title': text_cell(row.get('title') or row.get('app_name')),
                   'tags': features(row.get('tags')), 'genres': features(row.get('genres'))}
        elif kind == 'users':
            yield {'row_index': index, 'user_id': text_cell(row.get('user_id'))}
        else:
            reviews = row.get('reviews')
            if not isinstance(reviews, list):
                raise ValueError(f'reviews:{index}: reviews must be a list')
            for offset, review in enumerate(reviews):
                if not isinstance(review, dict):
                    raise ValueError(f'reviews:{index}: review must be a dictionary')
                label = review.get('recommend')
                yield {'row_index': index, 'review_index': offset,
                       'user_id': text_cell(row.get('user_id')),
                       'source_id': id_cell(review.get('item_id')),
                       'recommend': label if type(label) is bool else None,
                       'posted': text_cell(review.get('posted'))}


def convert(plan, destination, stop_after_chunks=None):
    start = time.perf_counter()
    sampling_stage = plan['source'].get('active_stage', 'S')
    if sampling_stage not in ('S', 'M', 'L') or sampling_stage not in plan['source']['sizes_users']:
        raise ValueError('Unknown sampling stage; expected S/M/L in frozen plan')
    sample_users = plan['source']['sizes_users'][sampling_stage]
    if type(sample_users) is not int or sample_users <= 0:
        raise ValueError('sample_users must be a positive integer')
    dest = Path(destination)
    dest.mkdir(parents=True, exist_ok=True)
    b = plan['budgets']
    inputs = {kind: {'sha256': sha(ROOT / plan['source'][kind]),
                     'bytes': (ROOT / plan['source'][kind]).stat().st_size}
              for kind in ('reviews', 'metadata')}
    for kind, item in inputs.items():
        if item['sha256'] != plan['source']['sha256'][kind]:
            raise ValueError(f'Input hash mismatch: {kind}')
    fingerprint = signature({'inputs': inputs, 'plan': plan, 'converter': sha(Path(__file__)),
                             'common': sha(Path(__file__).with_name('f1_common.py'))})
    manifest_path = dest / 'manifest.json'
    resumed = manifest_path.exists()
    if resumed:
        m = verify_conversion(dest)
        if m['fingerprint'] != fingerprint:
            raise ValueError('Resume input/config/code fingerprint mismatch')
    else:
        m = {'schema_version': 'f1-conversion.1', 'fingerprint': fingerprint,
             'inputs': inputs, 'plan_sha256': signature(plan), 'created_at_utc': now(),
             'chunks': {k: [] for k in ('metadata', 'users', 'reviews', 'selected')},
             'events': [], 'status': 'running'}
        save(manifest_path, m)
    reused = sum(len(chunks) for chunks in m['chunks'].values())
    if m['status'] == 'completed':
        return {'status': 'verified-reuse', 'reused_chunks': reused, 'new_chunks': 0,
                'elapsed_seconds': time.perf_counter() - start}
    # A crash can leave only an uncommitted .part. Preserve it; never append blindly.
    for orphan in dest.glob('*/*.part'):
        suffix = 0
        while orphan.with_suffix(f'.abandoned-{suffix}').exists():
            suffix += 1
        orphan.rename(orphan.with_suffix(f'.abandoned-{suffix}'))
    created = 0

    def stream(kind, rows):
        nonlocal created
        skip = sum(chunk['rows'] for chunk in m['chunks'][kind])
        count = size = 0
        handle = None
        folder = dest / kind
        folder.mkdir(exist_ok=True)

        def flush():
            nonlocal handle, count, size, created
            if handle is None:
                return
            handle.flush()
            handle.close()
            final = partial.with_suffix('.jsonl')
            partial.rename(final)
            m['chunks'][kind].append({'path': final.relative_to(dest).as_posix(),
                                      'rows': count, 'bytes': size, 'sha256': sha(final)})
            m['status'] = 'running'
            save(manifest_path, m)
            handle = None
            count = size = 0
            created += 1
            if stop_after_chunks and created >= stop_after_chunks:
                raise ControlledStop('Injected interruption after committed chunk')

        try:
            for i, row in enumerate(rows):
                if i < skip:
                    continue
                encoded = (json.dumps(row, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
                if len(encoded) > b['max_jsonl_chunk_bytes']:
                    raise ValueError('Single JSON row exceeds chunk byte budget')
                if handle and (count >= b['conversion_chunk_rows'] or size + len(encoded) > b['max_jsonl_chunk_bytes']):
                    flush()
                if handle is None:
                    partial = folder / f'{len(m["chunks"][kind]):05d}.part'
                    handle = partial.open('xb')
                handle.write(encoded)
                count += 1
                size += len(encoded)
            flush()
        finally:
            if handle:
                handle.close()

    try:
        for kind in ('metadata', 'users', 'reviews'):
            source_kind = 'metadata' if kind == 'metadata' else 'reviews'
            stream(kind, project(kind, ROOT / plan['source'][source_kind], b['max_literal_line_bytes']))
        # Bounded ID inventory only, no reviews held in memory. Same sampling as M0.
        from scripts.f1_common import chunks_rows
        users = set()
        for row in chunks_rows(dest, m, 'users'):
            user = row['user_id']
            if user and user.strip():
                users.add(user)
            if len(users) > 100000:
                raise ValueError('Unique ID inventory exceeded bounded pilot ceiling')
        selected = sorted(random.Random(plan['source']['sampling_seed']).sample(
            sorted(users), min(sample_users, len(users))))
        stream('selected', ({'user_id': x} for x in selected))
        m['status'] = 'completed'
        m['selected_users'] = len(selected)
        m['sampling_stage'] = sampling_stage
        m['unique_raw_users'] = len(users)
        m['events'].append({'at_utc': now(), 'status': 'completed', 'resumed': resumed,
                            'reused_chunks': reused, 'new_chunks': created,
                            'elapsed_seconds': time.perf_counter() - start})
        save(manifest_path, m)
        verify_conversion(dest)
        return m['events'][-1]
    except Exception as e:
        m['status'] = 'interrupted' if isinstance(e, ControlledStop) else 'failed'
        m['events'].append({'at_utc': now(), 'status': m['status'], 'error': str(e),
                            'reused_chunks': reused, 'new_chunks': created,
                            'elapsed_seconds': time.perf_counter() - start})
        save(manifest_path, m)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', default='configs/final/f1-pilot.json')
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--stop-after-chunks', type=int)
    args = parser.parse_args()
    plan = json.loads((ROOT / args.plan).read_text(encoding='utf-8'))
    try:
        print(json.dumps(convert(plan, ROOT / args.destination, args.stop_after_chunks), indent=2))
    except ControlledStop:
        raise SystemExit(75)
