"""Check discovery with Chrome and an isolated PostgreSQL container; save local evidence."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
from uuid import uuid4

from backend.app.config import ROOT
from scripts.check_f6 import command, postgres


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    base = 'http://127.0.0.1:8011'
    cli = [shutil.which('npx.cmd' if os.name == 'nt' else 'npx'), '--yes','--package',
           '@playwright/cli@0.1.23','playwright-cli','-s=discovery-'+uuid4().hex[:8]]
    js = (ROOT/'scripts/check_discovery_browser.cjs').read_text(encoding='utf8')
    body = out/'check.cjs'
    batch = json.loads((ROOT/'configs/discovery/steam-20261212.json').read_text(encoding='utf8'))
    body.write_text(js.replace('__OUTPUT__',json.dumps(str(out))).replace('__RELEASES__',json.dumps(batch['records'])),encoding='utf8')
    with postgres() as (_,url,_,_):
        env = {**os.environ,'DATABASE_URL':url,'ALLOWED_ORIGINS':base}
        def run(*args):
            return command([sys.executable,*args],env=env)
        run('-m','alembic','-c','backend/alembic.ini','upgrade','head')
        run('-c','from scripts.check_final_browser import seed_runtime; seed_runtime()')
        run('-m','scripts.import_discovery','configs/discovery/steam-20261212.json')
        run('-m','scripts.import_release_dates')
        with (out/'server.log').open('w',encoding='utf8') as log:
            api = subprocess.Popen([sys.executable,'-m','uvicorn','backend.app.main:app','--port','8011',
                                    '--no-proxy-headers','--no-access-log'],cwd=ROOT,env=env,stdout=log,stderr=log)
            try:
                for _ in range(100):
                    if api.poll() is not None:
                        raise RuntimeError('QA API exited')
                    try:
                        with urlopen(base+'/api/ready',timeout=1):
                            break
                    except (URLError,TimeoutError):
                        time.sleep(.3)
                else:
                    raise RuntimeError('QA API unavailable')
                command([*cli,'open',base,'--browser=chrome'],capture_output=True)
                run = subprocess.run([*cli,'run-code','--filename',str(body)],cwd=ROOT,capture_output=True,timeout=150,
                                     encoding='utf8',errors='replace')
                output = run.stdout
                (out/'browser.log').write_text(output+run.stderr,encoding='utf8')
                run.check_returncode()
                payload = json.loads(output.split('### Result',1)[1].strip().splitlines()[0])
                (out/'verification.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
                command([sys.executable,'-m','backend.admin','discovery-browser@example.com'],env=env,capture_output=True)
                result = subprocess.run([*cli,'run-code','--filename',str(ROOT/'scripts/check_discovery_research.cjs')],
                                        cwd=ROOT,capture_output=True,timeout=90,encoding='utf8',errors='replace')
                (out/'research.log').write_text(result.stdout+result.stderr,encoding='utf8')
                result.check_returncode()
                research = json.loads(result.stdout.split('### Result',1)[1].strip().splitlines()[0])
                (out/'research.json').write_text(json.dumps(research,indent=2),encoding='utf8')
                print(payload['status'],research['status'])
            finally:
                subprocess.run([*cli,'close'],cwd=ROOT,capture_output=True,timeout=30)
                api.terminate()
                api.wait(timeout=15)


if __name__ == '__main__':
    main()
