"""Read-only F4 integrity and fresh F5 resource gate; never starts DB/API/load."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
import time
from datetime import datetime,timezone
import psutil

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def verify_parent(config,root=ROOT,replacements=None):
    path=root/config['parent_acceptance']
    if digest(path)!=config['parent_sha256']:raise ValueError('F4 acceptance changed')
    receipt=read(path)
    if receipt['status']!='passed_local_core':raise ValueError('F4 not accepted')
    for name,expected in receipt['files'].items():
        path=(root/name).resolve()
        actual=digest(path) if path.is_relative_to(root.resolve()) else None
        if actual!=expected and replacements and name in replacements:
            change=replacements[name]
            snapshot=(root/change['snapshot']).resolve()
            if not snapshot.is_relative_to(root.resolve()) or digest(snapshot)!=expected or actual!=change['current_sha256']:
                raise ValueError('Invalid source supersession: '+name)
        elif actual!=expected:
            raise ValueError('F4 file changed: '+name)
    stage=read(root/config['stage']/'stage.json')
    manifest_path=root/stage['bundle']/'manifest.json'
    if digest(manifest_path)!=receipt['manifest_sha256']:raise ValueError('Stage anchor mismatch')
    manifest=read(manifest_path)
    if config['model_version']!=manifest['model_version'] or config['methods']!=['default',*manifest['methods']]:
        raise ValueError('Planned serving context mismatch')
    for name,expected in manifest['files'].items():
        path=(root/stage['bundle']/name).resolve()
        if not path.is_relative_to((root/stage['bundle']).resolve()) or digest(path)!=expected:
            raise ValueError('Bundle payload mismatch: '+name)
    for name,expected in manifest['code_pins'].items():
        path=(root/name).resolve()
        if not path.is_relative_to(root.resolve()) or digest(path)!=expected:raise ValueError('Serving code changed: '+name)
    actual={p.relative_to(root/stage['bundle']).as_posix() for p in (root/stage['bundle']).rglob('*') if p.is_file()}
    if actual!=set(manifest['files'])|{'manifest.json'}:raise ValueError('Unexpected serving payload')
    return {'accepted_files':len(receipt['files']),'manifest_sha256':receipt['manifest_sha256']}


def resource_gate(samples,config):
    return min(s['available_gib'] for s in samples)>=config['minimum_launch_available_gib']


def prepare(config_path,output,revision=None):
    if output.exists():raise FileExistsError('Choose a fresh output path')
    config=read(config_path)
    parent=verify_parent(config,replacements=read(revision)['replacements'] if revision else None)
    samples=[]
    for index in range(3):
        samples.append({'available_gib':psutil.virtual_memory().available/2**30,'disk_free_gib':psutil.disk_usage(str(ROOT)).free/2**30})
        if index<2:time.sleep(1)
    ready=resource_gate(samples,config)
    sources=['scripts/prepare_f5.py','scripts/f5_measurements.py','backend/app/login_throttle.py','tests/test_login_throttle.py','tests/test_f5_preparation.py']
    result={'schema':'f5-preparation.1','checked_at_utc':datetime.now(timezone.utc).isoformat(),
            'status':'prepared_resources_ready' if ready else 'prepared_blocked_resources',
            'parent':parent,'config_sha256':digest(config_path),'revision_sha256':digest(revision) if revision else None,'source_pins':{n:digest(ROOT/n) for n in sources},
            'samples':samples,'minimum_launch_available_gib':config['minimum_launch_available_gib'],
            'environment':{'os':platform.platform(),'python':platform.python_version(),'logical_cpus':psutil.cpu_count(),'ram_gib':psutil.virtual_memory().total/2**30},
            'planned_measured_requests':len(config['methods'])*len(config['supports'])*sum(config['clients'])*config['repeats']*config['measured_requests_per_client'],
            'execution':{'db_started':False,'http_load':'NOT RUN by this command','sql_profile':'NOT RUN by this command','browser_profile':'NOT RUN by this command','security_http':'NOT RUN by this command'},
            'next':'Use run_f5 with a fresh output and the same explicit revision; this CLI only verifies preparation, not runtime acceptance.'}
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8') as file:json.dump(result,file,indent=2);file.write('\n')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,default=Path('configs/final/f5.json'))
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--revision',type=Path,help='Explicit source supersession receipt')
    args=parser.parse_args()
    result=prepare(ROOT/args.config,ROOT/args.output,ROOT/args.revision if args.revision else None)
    print(json.dumps(result,indent=2))
    sys.exit(0 if result['status']=='prepared_resources_ready' else 2)
