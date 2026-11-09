"""Verify saved runs and compare their deterministic outputs, without retuning."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from scipy import sparse
import numpy as np
from scripts.survey_data import ROOT
from scripts.audit_output import audit_destination, write_audit


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--output',type=Path,help='Save fresh evidence outside accepted M1 runs')
    mode.add_argument('--record',action='store_true',help='Create aggregate acceptance once; refuse overwrite')
    args=parser.parse_args()
    destination=audit_destination(ROOT/'experiments/m1',record=args.record,output=args.output)
    evidence = {'commands': []}
    for args in (['-m', 'pip', 'check'], ['-m', 'pytest', '-q'], ['-m', 'scripts.verify_m1']):
        result = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        evidence['commands'].append({'args': args, 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
    base = ROOT / 'experiments/m1'
    latest = json.loads((base / 'latest.json').read_text())['run_id']
    current = base / latest
    runs = sorted(p for p in base.iterdir() if p.is_dir() and (p / 'manifest.json').exists())
    comparable = [p for p in runs if p != current and (p/'config.json').read_bytes() == (current/'config.json').read_bytes()]
    if not comparable:
        raise ValueError('Need two completed runs with the same config to verify reproducibility')
    previous = comparable[-1]
    for name in ('metrics.json', 'cohorts.json', 'data_summary.json'):
        assert json.loads((previous/name).read_text()) == json.loads((current/name).read_text()), name
    manifests = [json.loads((p/'manifest.json').read_text()) for p in (previous, current)]
    assert manifests[0]['input_hashes'] == manifests[1]['input_hashes']
    artifacts = [ROOT / m['artifact_path'] for m in manifests]
    for name in ('splits.json', 'cases.json'):
        assert (artifacts[0]/name).read_bytes() == (artifacts[1]/name).read_bytes()
    for name in ('features', 'interactions', 'cf'):
        a, b = [sparse.load_npz(p/'model'/f'{name}.npz') for p in artifacts]
        assert a.shape == b.shape and (a != b).nnz == 0
    evidence.update({'status': 'passed', 'compared_runs': [previous.name, current.name],
                     'repeat_equal': ['inputs', 'metrics', 'cohorts', 'data_summary', 'splits', 'cases', 'features', 'train_matrix', 'itemcf_matrix'],
                     'note': 'Timing and timestamp fields intentionally excluded; first run predates added timing instrumentation.'})
    write_audit(destination, evidence)
    print('PASS: dependency check, pytest, real-data audit and repeatability across two completed runs')


if __name__ == '__main__':
    main()
