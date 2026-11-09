"""Read-only resource inventory for final-term data/Spark gates; no job is launched."""
import argparse
from datetime import datetime,timezone
import importlib.util
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
from urllib.request import urlopen
import psutil
from scripts.survey_data import ROOT,write_json


def probe(args):
    try:
        result=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=15)
        return {'exit_code':result.returncode,'output':(result.stdout+result.stderr).strip()}
    except (OSError,subprocess.TimeoutExpired) as e:return {'unavailable':type(e).__name__}


def swap_observation():
    """Windows PDH counters can be disabled while physical RAM remains readable."""
    try:
        return {'swap_used_gib': psutil.swap_memory().used / 2**30}
    except (OSError, RuntimeError) as exc:
        return {'swap_used_gib': None, 'swap_unavailable': str(exc)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--api-url',default='http://127.0.0.1:8000/api/health')
    parser.add_argument('--samples',type=int,default=3)
    parser.add_argument('--interval',type=float,default=1)
    args=parser.parse_args()
    if not 1<=args.samples<=20 or not 0<=args.interval<=3:
        parser.error('samples must be 1..20; interval must be 0..3 seconds')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    measurements=[]
    for i in range(args.samples):
        memory=psutil.virtual_memory()
        measurements.append({'at_utc':datetime.now(timezone.utc).isoformat(),
            'ram_available_gib':memory.available/2**30,'cpu_percent':psutil.cpu_percent(interval=.2),
            **swap_observation()})
        if i+1<args.samples:time.sleep(args.interval)
    try:
        with urlopen(args.api_url,timeout=5) as response:
            health={'http_status':response.status,'body':json.load(response)}
    except Exception as exc:
        health={'unavailable':type(exc).__name__}
    environment_probe="import importlib.util,json,platform; print(json.dumps({'python':platform.python_version(),'modules':{n:importlib.util.find_spec(n) is not None for n in ('onnxruntime','tokenizers','pyspark','pyarrow')}}))"
    environments={}
    for name in ('.venv','.venv-semantic','.venv-bigdata'):
        executable=ROOT/name/'Scripts/python.exe'
        environments[name]=probe([str(executable),'-c',environment_probe]) if executable.exists() else {'exists':False}
    result={'measured_at_utc':datetime.now(timezone.utc).isoformat(),'platform':platform.platform(),
        'python':platform.python_version(),'python_executable':str(Path(sys.executable).relative_to(ROOT)),
        'physical_cores':psutil.cpu_count(logical=False),'logical_cores':psutil.cpu_count(),
        'ram_total_gib':psutil.virtual_memory().total/2**30,'ram_available_gib':measurements[-1]['ram_available_gib'],
        'ram_available_min_gib':min(row['ram_available_gib'] for row in measurements),'samples':measurements,
        'project_disk_free_gib':shutil.disk_usage(ROOT).free/2**30,
        'installed_optional_modules':{n:importlib.util.find_spec(n) is not None for n in ('torch','sentence_transformers','pyspark','pyarrow')},
        'environments':environments,'api_health':health,
        'node':probe(['node','--version']),'npm':probe(['npm.cmd','--version']),
        'docker_containers':probe(['docker','ps','--format','{{.Names}} {{.Status}} {{.Ports}}']),
        'java':probe(['java','-version']),'gpu':probe(['nvidia-smi','--query-gpu=name,memory.total,memory.free','--format=csv,noheader']),
        'next_stage_constraints':['Do not replace the M1/M4 sample or artifacts.',
            'Semantic extension already has historical audit evidence; runtime availability is probed per environment, not inferred from the main venv.',
            'No review/query text as item metadata; preserve the pinned tags/genres input policy.',
            'No large-data download or Spark allocation until headroom is checked again; use streaming conversion and a small local Spark pilot first.',
            'Local Spark is not evidence of multi-node scaling. Expanded data requires a versioned dataset and rerunning every baseline.'],
        'status':'inventory only; this command does not benchmark semantic inference or Spark',
        'limits':['Available RAM is a short snapshot, not reserved memory or a workload peak.',
                  'GPU inventory is not a GPU training authorization.']}
    destination=args.output or ROOT/'experiments/preflight'/stamp/'resources.json'
    write_json(destination,result)
    print(destination)


if __name__=='__main__':main()
