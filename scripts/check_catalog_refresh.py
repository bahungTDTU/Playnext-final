"""Exercise an actual catalog update while Chrome and the QA API remain open."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.request import urlopen
from urllib.error import URLError
from uuid import uuid4
from backend.app.config import ROOT
from scripts.check_f6 import command,postgres


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    base='http://127.0.0.1:8011'
    cli=[shutil.which('npx.cmd' if os.name=='nt' else 'npx'),'--yes','--package','@playwright/cli@0.1.23','playwright-cli','-s=refresh-'+uuid4().hex[:8]]
    manifest='configs/discovery/storebrowse-20261212.json'
    row=next(x for x in json.loads((ROOT/manifest).read_text(encoding='utf8'))['records'] if x['source_id']=='400')
    with postgres() as (_,url,_,_):
        env={**os.environ,'DATABASE_URL':url,'ALLOWED_ORIGINS':base}
        def run(*a):command([sys.executable,*a],env=env)
        run('-m','alembic','-c','backend/alembic.ini','upgrade','head')
        run('-c','from scripts.check_final_browser import seed_runtime;seed_runtime()')
        run('-m','scripts.import_discovery','configs/discovery/steam-20261212.json')
        run('-m','scripts.import_release_dates')
        with (out/'server.log').open('w',encoding='utf8') as log:
            api=subprocess.Popen([sys.executable,'-m','uvicorn','backend.app.main:app','--port','8011','--no-proxy-headers','--no-access-log'],env=env,cwd=ROOT,stdout=log,stderr=log)
            try:
                for _ in range(100):
                    if api.poll() is not None:raise RuntimeError('QA API exited')
                    try:
                        with urlopen(base+'/api/ready',timeout=1):break
                    except (TimeoutError,URLError):time.sleep(.3)
                command([*cli,'open',base,'--browser=chrome'],capture_output=True)
                for phase in ('before','after'):
                    if phase=='after':run('-m','scripts.import_discovery',manifest)
                    code=(ROOT/'scripts/check_catalog_refresh.cjs').read_text(encoding='utf8').replace('__DIR__',json.dumps(str(out))).replace('__PHASE__',json.dumps(phase)).replace('__ROW__',json.dumps(row))
                    script=out/(phase+'.cjs');script.write_text(code,encoding='utf8')
                    proc=subprocess.run([*cli,'run-code','--filename',str(script)],cwd=ROOT,encoding='utf8',errors='replace',capture_output=True,timeout=150)
                    (out/(phase+'.log')).write_text(proc.stdout+proc.stderr,encoding='utf8');proc.check_returncode()
                    result=json.loads(proc.stdout.split('### Result',1)[1].strip().splitlines()[0])
                    (out/(phase+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
            finally:
                subprocess.run([*cli,'close'],cwd=ROOT,capture_output=True,timeout=30);api.terminate();api.wait(timeout=15)


if __name__=='__main__':main()
