"""Independent artifact integrity checks; fails loudly on a broken M0 sample."""
import json
from pathlib import Path
from scripts.survey_data import ROOT, digest


def verify():
    manifest = json.loads((ROOT / 'experiments/m0/manifest.json').read_text(encoding='utf-8'))
    report = json.loads((ROOT / 'experiments/m0/survey.json').read_text(encoding='utf-8'))
    folder = ROOT / manifest['config']['processed']
    for name, checksum in manifest['outputs'].items():
        assert digest(folder / name) == checksum, name
    games = json.loads((folder / 'games.json').read_text(encoding='utf-8'))
    users = json.loads((folder / 'users.json').read_text(encoding='utf-8'))
    rows = [json.loads(line) for line in (folder / 'interactions.jsonl').read_text(encoding='utf-8').splitlines()]
    items = {game['source_id'] for game in games}
    assert len(items) == len(games) == report['sample']['items']
    assert len(set(users)) == len(users) == report['sample']['users']
    assert len(rows) == len({(row['user_id'], row['source_id']) for row in rows}) == report['sample']['interactions']
    assert all(row['source_id'] in items and row['user_id'] in users and row['positive'] is True for row in rows)
    print(f'PASS: {len(users)} users, {len(games)} games, {len(rows)} unique positive joined pairs; all hashes match')


if __name__ == '__main__':
    verify()
