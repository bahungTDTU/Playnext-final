"""Prepare the configured local models and serve the built Playnext frontend."""
import argparse
import json
import os
import sys

import uvicorn

from backend.app.config import ROOT, origins
from backend.app.db import connect
from backend.seed import seed
from backend.seed_final import seed_final
from backend.seed_m4 import import_runs as import_m4_runs
from backend.seed_semantic import import_runs as import_semantic_runs


def seed_optional(path, sessions, importer):
    if not path.exists():
        return
    try:
        descriptor = json.loads(path.read_text(encoding='utf-8'))
        if descriptor is False:
            return
        if not isinstance(descriptor, dict):
            raise ValueError('Expected an object in the serving pointer')
        with sessions() as db:
            importer(db, descriptor)
    except (OSError, ValueError, KeyError) as exc:
        print(f'Optional model {path.name} skipped ({type(exc).__name__}).', file=sys.stderr)


def import_expanded(db, descriptor):
    seed_final(db, descriptor)
    db.commit()


def prepare_models():
    engine, sessions = connect()
    try:
        with sessions() as db:
            print(f'Imported {seed(db)} baseline games.', flush=True)
        seed_optional(ROOT/'configs/m4-serving.json', sessions,
                      lambda db, pointer: import_m4_runs(db, [pointer['run_id']]))
        seed_optional(ROOT/'configs/semantic-serving.json', sessions,
                      lambda db, pointer: import_semantic_runs(db, [pointer['run_id']]))
        expanded = ROOT/os.getenv('F4_SERVING_POINTER', 'configs/f4-serving.json')
        seed_optional(expanded, sessions, import_expanded)
    finally:
        engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--discovery', action='store_true', help='Restore the approved Discovery batches and historical dates.')
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('--port must be between 1 and 65535')

    prepare_models()
    if args.discovery:
        from scripts.import_discovery import publish
        from scripts.import_release_dates import attach
        engine, sessions = connect()
        try:
            with sessions.begin() as db:
                for filename in ('steam-20261212.json', 'storebrowse-20261212.json'):
                    if filename == 'storebrowse-20261212.json':
                        attach(db)
                    publish(db, json.loads((ROOT/'configs/discovery'/filename).read_text(encoding='utf8')))
        finally:
            engine.dispose()
    loopback_origins = [f'http://127.0.0.1:{args.port}', f'http://localhost:{args.port}']
    os.environ['ALLOWED_ORIGINS'] = ','.join(dict.fromkeys([*origins(), *loopback_origins]))
    print(f'Open {loopback_origins[0]} (Ctrl+C stops API/web; database remains in its volume).', flush=True)
    uvicorn.run('backend.app.main:app', host='127.0.0.1', port=args.port,
                proxy_headers=False, access_log=False)


if __name__ == '__main__':
    main()
