"""Independent stdlib semantics oracle on the same typed source projection."""
from collections import Counter, defaultdict
import hashlib
import json
import time
from scripts.f1_common import chunks_rows, verify_conversion, save
from scripts.survey_data import source_id, posted_date


def reference(directory, destination):
    start = time.perf_counter()
    m = verify_conversion(directory)
    if m['status'] != 'completed':
        raise ValueError('Conversion is incomplete')
    games = {}
    quality = Counter()
    for row in chunks_rows(directory, m, 'metadata'):
        quality['metadata_rows'] += 1
        item = source_id(row['source_id'])
        if item is None:
            quality['metadata_invalid_id'] += 1
        elif item in games:
            quality['metadata_duplicate_id'] += 1
        else:
            games[item] = {k: row[k] for k in ('title', 'tags', 'genres')} | {'source_id': item}
    users = {r['user_id'] for r in chunks_rows(directory, m, 'selected')}
    pairs = defaultdict(list)
    for r in chunks_rows(directory, m, 'reviews'):
        if r['user_id'] not in users:
            continue
        quality['selected_review_rows'] += 1
        item = source_id(r['source_id'])
        if item is None:
            quality['invalid_item_id'] += 1
            continue
        if r['recommend'] is None:
            quality['invalid_label'] += 1
            continue
        date = posted_date(r['posted'])
        quality['incomplete_date' if date is None else 'complete_date'] += 1
        quality['positive_rows' if r['recommend'] else 'negative_rows'] += 1
        pairs[r['user_id'], item].append((r['recommend'], date))
    interactions = []
    counts = Counter()
    used = set()
    for (user, item), observations in sorted(pairs.items()):
        quality['duplicate_pair_rows'] += len(observations) - 1
        if len({x[0] for x in observations}) > 1:
            quality['conflicting_pairs_removed'] += 1
        elif observations[0][0]:
            if item not in games:
                quality['positive_pairs_without_metadata'] += 1
                continue
            dates = sorted(date for _, date in observations if date)
            interactions.append({'user_id': hashlib.sha256(('ucsd-steam-v1:' + user).encode()).hexdigest(),
                                 'source_id': item, 'positive': True,
                                 'posted_date': dates[0] if dates else None})
            counts[user] += 1
            used.add(item)
        else:
            quality['negative_pairs_removed'] += 1
    output = {'users': sorted(hashlib.sha256(('ucsd-steam-v1:' + u).encode()).hexdigest() for u in users),
              'games': [games[x] for x in sorted(used)],
              'interactions': sorted(interactions, key=lambda r: (r['user_id'], r['source_id'])),
              'quality': {key: quality[key] for key in QUALITY_KEYS},
              'eligibility': {str(k): sum(counts[u] >= k + 1 for u in users) for k in (1, 3, 5)},
              'history_histogram': dict(sorted(Counter(counts[u] for u in users).items())),
              'tag_counts': dict(sorted(Counter(t for x in used for t in games[x]['tags']).items())),
              'genre_counts': dict(sorted(Counter(t for x in used for t in games[x]['genres']).items()))}
    save(destination, output)
    return {'elapsed_seconds': time.perf_counter() - start,
            'users': len(users), 'items': len(used), 'interactions': len(interactions),
            'scope': 'chunk verification + stdlib cleaning + canonical JSON; excludes literal conversion'}


QUALITY_KEYS = ('metadata_rows', 'metadata_invalid_id', 'metadata_duplicate_id', 'selected_review_rows',
                'invalid_item_id', 'invalid_label', 'complete_date', 'incomplete_date',
                'positive_rows', 'negative_rows', 'duplicate_pair_rows', 'conflicting_pairs_removed',
                'positive_pairs_without_metadata', 'negative_pairs_removed')


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--conversion', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    result = reference(a.conversion, a.output)
    save(a.output.with_name('reference-timing.json'), result)
    print(json.dumps(result, indent=2))
