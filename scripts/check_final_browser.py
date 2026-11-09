"""Run real browser smoke or the frozen F5 protocol with disposable DB and API."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
from urllib.error import URLError
from urllib.request import urlopen
from uuid import uuid4

import psutil

from scripts.check_f6 import command, postgres
from scripts.f1_common import ROOT

FROZEN = ROOT/'output/final/f5/20261031-stability'


def qa_app():
    from fastapi.routing import APIRoute
    from backend.app.artwork import ArtworkCache
    from backend.app.main import create_app

    app = create_app()

    async def reset(mode: str):
        if mode != 'normal':
            raise ValueError('Only the real upstream is used for this protocol')
        old = app.state.artwork
        await old.close()
        app.state.artwork = ArtworkCache(old.client)
        return {'qa_mode': mode}

    app.router.routes.insert(0, APIRoute('/qa/artwork-mode/{mode}', reset, methods=['GET']))
    return app


def seed_runtime():
    from backend.app.db import connect
    from backend.seed import seed
    from backend.seed_final import seed_final

    descriptor = json.loads((ROOT/'output/final/f4/f4-20261024-a/stage.json').read_text(encoding='utf-8'))
    engine, sessions = connect()
    try:
        with sessions() as db:
            seed(db)
            seed_final(db, descriptor)
            db.commit()
    finally:
        engine.dispose()


def host_sample():
    sample = {'time': datetime.now(timezone.utc).isoformat(), 'ram_gib': psutil.virtual_memory().available/2**30}
    if sys.platform == 'win32':
        import ctypes
        from ctypes import wintypes

        user = ctypes.windll.user32
        user.GetForegroundWindow.restype = wintypes.HWND
        user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        hwnd = user.GetForegroundWindow()
        pid = wintypes.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value:
            try:
                sample['foreground'] = psutil.Process(pid.value).name()
                if sample['foreground'].lower() == 'chrome.exe':
                    title = ctypes.create_unicode_buffer(256)
                    user.GetWindowTextW(hwnd, title, len(title))
                    sample['playnext_chrome'] = 'Playnext' in title.value
            except psutil.Error:
                pass
    return sample


def wait_for_foreground():
    if sys.platform != 'win32':
        raise RuntimeError('The frozen protocol requires Windows foreground verification')
    print('Bring the headed Playnext Chrome window to the foreground', flush=True)
    for _ in range(75):
        if host_sample().get('playnext_chrome'):
            return True
        time.sleep(1)
    return False


def measure(output, cli):
    receipt = json.loads((FROZEN/'acceptance.json').read_text(encoding='utf-8'))
    rows = []
    for i in range(4):
        batch = FROZEN/f'batch-{i}.cjs'
        expected = receipt['sha256'][batch.relative_to(ROOT).as_posix()]
        if hashlib.sha256(batch.read_bytes()).hexdigest() != expected:
            raise ValueError('Frozen F5 script hash mismatch')
        raw = command([*cli, 'run-code', '--filename', str(batch)], capture_output=True, timeout=60).stdout
        (output/f'batch-{i}.txt').write_text(raw, encoding='utf-8')
        payload = json.loads(raw.split('### Result', 1)[1].strip().splitlines()[0])
        (output/f'trace-{i}.json').write_text(json.dumps(payload['trace']), encoding='utf-8')
        rows.extend(payload['rows'])
    results = []
    for row in rows:
        entries = row['entries']
        last = entries[-1] if entries else None
        results.append({'width': row['width'], 'repeat': row['repeat'], 'cache': row['cache'],
                        'lcp_ms': last['time'] if last else None, 'cls': row['cls'], 'hero_image': row['heroImage'],
                        'lcp_element': last['tag'] if last else None,
                        'artwork_api_requests': len(row['resources']),
                        'valid_visibility': row['focus'] and row['visibilityState'] == 'visible' and
                        all(event['state'] == 'visible' for event in row['visibility'])})
    return results


def run(output, lcp):
    output.mkdir(parents=True, exist_ok=False)
    samples = [host_sample()]
    for _ in range(2):
        time.sleep(1)
        samples.append(host_sample())
    report = {'scope': 'frozen F5 20-navigation protocol' if lcp else 'F6 real browser smoke',
              'status': 'failed', 'preflight': samples}
    try:
        if lcp and min(sample['ram_gib'] for sample in samples) < 2:
            report['status'] = 'blocked_resources'
            return report
        port = 8002 if lcp else 8000
        base = f'http://127.0.0.1:{port}'
        npx = shutil.which('npx.cmd' if os.name == 'nt' else 'npx')
        if not npx:
            raise RuntimeError('npx is required')
        cli = [npx, '--yes', '--package', '@playwright/cli@0.1.23', 'playwright-cli', '-s=playnext-'+uuid4().hex[:8]]
        child_env = {'npm_config_cache': str(output/'npm-cache')}
        os.environ.update(child_env)
        with postgres() as (_, url, _, _):
            env = {**os.environ, 'DATABASE_URL': url, 'ALLOWED_ORIGINS': base}
            command([sys.executable, '-m', 'alembic', '-c', 'backend/alembic.ini', 'upgrade', 'head'], env=env)
            command([sys.executable, '-c', 'from scripts.check_final_browser import seed_runtime; seed_runtime()'], env=env)
            target = 'scripts.check_final_browser:qa_app' if lcp else 'backend.app.main:app'
            args = [sys.executable, '-m', 'uvicorn', target, '--host', '127.0.0.1', '--port', str(port),
                    '--no-access-log', '--no-proxy-headers']
            if lcp:
                args.append('--factory')
            stop = threading.Event()
            monitored = []

            def monitor():
                while not stop.wait(1):
                    sample = host_sample()
                    monitored.append(sample)
                    if lcp and sample['ram_gib'] < 1.25:
                        report['runtime_budget_breached'] = True
                        if api.poll() is None:
                            api.terminate()
                        return

            worker = threading.Thread(target=monitor, daemon=True)
            with (output/'server.log').open('w', encoding='utf-8') as log:
                api = subprocess.Popen(args, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
                try:
                    for _ in range(80):
                        if api.poll() is not None:
                            raise RuntimeError('Owned API exited')
                        try:
                            with urlopen(base+'/api/ready?context=f3', timeout=1) as response:
                                if response.status == 200:
                                    break
                        except (URLError, TimeoutError):
                            time.sleep(.25)
                    else:
                        raise RuntimeError('API did not become ready')
                    command([*cli, 'open', base, '--browser=chrome', *(['--headed'] if lcp else [])], timeout=90)
                    if lcp and not wait_for_foreground():
                        report['status'] = 'blocked_foreground'
                        return report
                    worker.start()
                    if lcp:
                        report['rows'] = measure(output, cli)
                    else:
                        raw = command([*cli, 'run-code', '--filename', str(ROOT/'scripts/browser_smoke.cjs')],
                                      capture_output=True, timeout=80).stdout
                        (output/'browser-smoke.log').write_text(raw, encoding='utf-8')
                        report['browser'] = json.loads(raw.split('### Result', 1)[1].strip().splitlines()[0])
                finally:
                    stop.set()
                    if worker.is_alive():
                        worker.join()
                    try:
                        subprocess.run([*cli, 'close'], cwd=ROOT, timeout=30, check=False)
                    finally:
                        if api.poll() is None:
                            api.terminate()
                        api.wait(timeout=15)
                        (output/'host-samples.json').write_text(json.dumps(monitored, indent=2), encoding='utf-8')
        if lcp:
            rows = report['rows']
            report['lcp_failures'] = sum(r['lcp_ms'] is None or r['lcp_ms'] > 2500 for r in rows)
            report['cls_failures'] = sum(r['cls'] > .1 for r in rows)
            report['artwork_api_requests'] = sum(r['artwork_api_requests'] for r in rows)
            report['verified_foreground'] = bool(monitored) and all(r.get('playnext_chrome', False) for r in monitored)
            if (len(rows) == 20 and report['lcp_failures'] == report['cls_failures'] == 0
                    and all(r['valid_visibility'] and r['hero_image'] for r in rows) and report['verified_foreground']
                    and min(r['ram_gib'] for r in monitored) >= 1.25):
                report['status'] = 'passed'
        elif report['browser']['status'] == 'passed':
            report['status'] = 'passed'
        return report
    finally:
        (output/'verification.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--lcp', action='store_true')
    args = parser.parse_args()
    result = run(args.output.resolve(), args.lcp)
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}, indent=2))
    raise SystemExit(0 if result['status'] == 'passed' else 1)
