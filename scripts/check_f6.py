"""Run the final runtime gate and a backup/restore drill in disposable PostgreSQL."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
from uuid import uuid4

from scripts.f1_common import ROOT


def command(args, **options):
    return subprocess.run(args, cwd=ROOT, check=True, encoding='utf-8', errors='replace', **options)


@contextmanager
def postgres():
    name = 'playnext-f6-' + uuid4().hex[:12]
    password = secrets.token_hex(24)
    user, database = 'playnext_qa', 'playnext_qa'
    docker = ['docker', 'exec', name]
    container_id = command(
        ['docker', 'run', '-d', '--rm', '--name', name, '--label', 'playnext.disposable=f6',
         '-p', '127.0.0.1::5432', '--tmpfs', '/var/lib/postgresql/data:size=384m',
         '-e', 'POSTGRES_PASSWORD', '-e', f'POSTGRES_USER={user}', '-e', f'POSTGRES_DB={database}',
         'postgres:17.5-alpine'],
        env={**os.environ, 'POSTGRES_PASSWORD': password}, capture_output=True,
    ).stdout.strip()
    try:
        port = command(['docker', 'port', name, '5432/tcp'], capture_output=True).stdout.strip().rsplit(':', 1)[1]
        for _ in range(60):
            ready = subprocess.run([*docker, 'pg_isready', '-h', '127.0.0.1', '-U', user, '-d', database],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            if ready.returncode == 0:
                break
            time.sleep(1)
        else:
            raise RuntimeError('Disposable PostgreSQL did not become ready')
        url = f'postgresql+psycopg://{user}:{password}@127.0.0.1:{port}/{database}'
        yield docker, url, user, database
    finally:
        command(['docker', 'stop', '--time', '5', container_id], capture_output=True)


def drill(docker, url, user, database):
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine
    from sqlalchemy.engine import make_url
    from sqlalchemy.orm import Session

    from backend.app.main import create_app
    from backend.seed import seed
    from backend.seed_final import seed_final
    from scripts.f4_database import snapshot

    descriptor = json.loads((ROOT/'output/final/f4/f4-20261024-a/stage.json').read_text(encoding='utf-8'))
    origin = 'http://127.0.0.1:8000'
    restored = 'playnext_restored'
    engine = create_engine(url)
    restored_url = make_url(url).set(database=restored)
    restored_engine = create_engine(restored_url)
    try:
        with Session(engine) as db:
            games = seed(db)
            imported = seed_final(db, descriptor)
            db.commit()
        credentials = {'email': 'f6@example.com', 'password': secrets.token_hex(20)}
        with TestClient(create_app(url, final_pointer=descriptor), headers={'Origin': origin}) as client:
            assert client.get('/api/ready?context=f3').status_code == 200
            register = client.post('/api/auth/register', json={**credentials, 'password_confirmation': credentials['password']})
            assert register.status_code == 201
            login = client.post('/api/auth/login', json=credentials)
            assert login.status_code == 200
            headers = {'X-CSRF-Token': login.json()['csrf_token']}
            game = client.get('/api/games').json()['items'][0]['id']
            prefs = client.put('/api/me/preferences', headers=headers, json={'game_ids': [game]})
            assert prefs.status_code == 200
            recommendations = client.get('/api/me/recommendations?context=f3&model=popular').json()
            assert recommendations['context'] == 'f3' and len(recommendations['items']) == 10
        with Session(engine) as db:
            before = snapshot(db)
        archive = '/tmp/playnext-f6.dump'
        command([*docker, 'pg_dump', '-U', user, '-Fc', '-f', archive, database])
        command([*docker, 'createdb', '-U', user, restored])
        command([*docker, 'pg_restore', '-U', user, '--exit-on-error', '-d', restored, archive])
        with Session(restored_engine) as db:
            after = snapshot(db)
        if before != after:
            raise RuntimeError('Restored database differs from source')
        with TestClient(create_app(restored_url, final_pointer=False), headers={'Origin': origin}) as client:
            assert client.get('/api/ready').status_code == 200
            assert client.get('/api/ready?context=f3').status_code == 503
        with TestClient(create_app(restored_url, final_pointer=descriptor), headers={'Origin': origin}) as client:
            assert client.get('/api/ready?context=f3').status_code == 200
            login = client.post('/api/auth/login', json=credentials)
            assert login.status_code == 200
            assert client.get('/api/me/preferences').json()['game_ids'] == [game]
            replay = client.get('/api/me/recommendations?context=f3&model=popular').json()
            assert replay['items'] == recommendations['items']
        return {'backup_restore': 'passed', 'rollback_reenable_restored_database': 'passed',
                'legacy_games': games, 'expanded_games_inserted': imported['inserted_games'],
                'restored_row_counts': {name: value['count'] for name, value in before.items()}}
    finally:
        restored_engine.dispose()
        engine.dispose()


def check(output):
    output.mkdir(parents=True, exist_ok=False)
    report = {'started_at_utc': datetime.now(timezone.utc).isoformat(), 'status': 'failed'}
    python = [sys.executable, '-m']
    try:
        with postgres() as (docker, url, user, database):
            env = {**os.environ, 'DATABASE_URL': url, 'ALLOWED_ORIGINS': 'http://127.0.0.1:8000,http://localhost:5173',
                   'PYTEST_ADDOPTS': f'--basetemp="{output / "pytest-tmp"}"'}
            command([*python, 'alembic', '-c', 'backend/alembic.ini', 'upgrade', 'head'], env=env)
            command([*python, 'scripts.check_m2', '--output', str(output/'runtime.json')], env=env)
            command(['node', 'scripts/check_i18n.cjs'], env=env)
            report.update(drill(docker, url, user, database))
        report['status'] = 'passed'
    except Exception as exc:
        report['failure_type'] = type(exc).__name__
        raise
    finally:
        (output/'f6-verification.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    check(args.output.resolve())
