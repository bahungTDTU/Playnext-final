"""Stage public base-game metadata one App ID at a time for editorial review."""
import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import time

import httpx


def fetch(client, appid):
    response = client.get('https://store.steampowered.com/api/appdetails',
                          params={'appids': appid, 'l': 'english', 'cc': 'us'}, timeout=20)
    if response.status_code == 429:
        after = response.headers.get('Retry-After', '60')
        try:
            seconds = int(after)
        except ValueError:
            seconds = int((parsedate_to_datetime(after) - datetime.now(timezone.utc)).total_seconds())
        raise RuntimeError(f'Steam rate limit. Resume after at least {max(1, seconds)} seconds.')
    response.raise_for_status()
    entry = response.json()[appid]
    if not entry.get('success'):
        raise ValueError(f'{appid}: Steam returned no record; review this ID')
    data = entry['data']
    if str(data['steam_appid']) != appid:
        raise ValueError('App ID mismatch')
    if data['type'] != 'game' or data['release_date']['coming_soon']:
        return {'excluded': appid, 'type': data['type'], 'upcoming': data['release_date']['coming_soon']}
    released = None
    for fmt in ('%b %d, %Y', '%d %b, %Y', '%d %b %Y'):
        try:
            released = datetime.strptime(data['release_date']['date'], fmt).date().isoformat()
            break
        except ValueError:
            continue
    return {'source_id': appid, 'type': 'game', 'title': data['name'], 'released': released,
            'genres': [g['description'] for g in data.get('genres', [])], 'tags': [],
            'review_count': None, 'positive_percent': None, 'franchise': None,
            'url': f'https://store.steampowered.com/app/{appid}/',
            'observed_at': datetime.now(timezone.utc).isoformat()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('ids', nargs='+', type=int)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    with httpx.Client() as client:
        for value in dict.fromkeys(args.ids):
            if value <= 0:
                parser.error('Steam IDs must be positive')
            dest = args.directory / f'{value}.json'
            if dest.exists():
                continue
            record = fetch(client, str(value))
            temp = dest.with_suffix('.partial')
            temp.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
            temp.replace(dest)
            print(value, 'excluded' if 'excluded' in record else 'staged', flush=True)
            time.sleep(2)


if __name__ == '__main__':
    main()
