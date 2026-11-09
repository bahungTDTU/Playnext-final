"""F0 read-only runtime/registry/HTTP evidence from the current project root."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.request import urlopen

import psutil
from fastapi.testclient import TestClient
from sqlalchemy import text
from backend.app.config import ROOT
from backend.app.main import create_app
from scripts.survey_data import digest, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--api-url', default='http://127.0.0.1:8000')
    args = parser.parse_args()
    http = {}
    for route in ('/api/health', '/api/games?page=1', '/'):
        with urlopen(args.api_url+route, timeout=10) as response:
            body = response.read()
            http[route] = {'status_code': response.status, 'bytes': len(body)}
            if route=='/api/health':
                http[route]['health'] = json.loads(body)
            elif route=='/':
                assert body == (ROOT/'frontend/dist/index.html').read_bytes()
                http[route]['matches_current_dist'] = True
                for path in re.findall(rb'(?:src|href)="(/assets/[^\"]+)"', body):
                    asset = path.decode()
                    with urlopen(args.api_url+asset, timeout=10) as item:
                        assert item.read() == (ROOT/'frontend/dist'/asset.lstrip('/')).read_bytes()
                    http[asset] = {'matches_current_dist': True}
    listeners = []
    for socket in psutil.net_connections(kind='tcp'):
        if socket.status == psutil.CONN_LISTEN and socket.laddr.port == 8000:
            process = psutil.Process(socket.pid)
            launcher = process.parent()
            listeners.append({'pid': socket.pid, 'cwd_matches_project_root': Path(process.cwd()).resolve()==ROOT,
                              'launched_from_project_venv': bool(launcher) and str(ROOT/'.venv/Scripts/python.exe') in launcher.cmdline(),
                              'serves_expected_module': 'backend.app.main:app' in process.cmdline()})
    assert listeners and all(row['cwd_matches_project_root'] and row['serves_expected_module'] and row['launched_from_project_venv'] for row in listeners)
    with TestClient(create_app()) as client:
        services = {name: getattr(client.app.state, attribute) for name, attribute in
                    (('m1','recommender'),('m4','advanced'),('semantic','semantic'))}
        assert all(services.values()), 'A previously enabled model family failed its runtime gate'
        with client.app.state.sessions() as db:
            counts = {table: db.scalar(text('SELECT count(*) FROM '+table)) for table in
                      ('users','games','model_versions','experiment_runs')}
            version = db.scalar(text('SHOW server_version'))
            schema = db.scalar(text('SELECT version_num FROM alembic_version'))
        probe = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'status':'passed',
                 'http': http, 'server_source': listeners, 'database': {'version':version, 'schema':schema,'counts':counts},
                 'models_loaded': {name: {'loaded':bool(service),'run_id':service.run_id} for name,service in services.items()},
                 'limits':['Read-only startup/HTTP probe; user journey is measured separately in browser.',
                           'No inference timing or production-readiness claim.']}
    write_json(args.output, probe)
    print(json.dumps(probe,ensure_ascii=False))


if __name__=='__main__':main()
