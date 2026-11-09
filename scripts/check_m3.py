"""Validate fresh Python environment, frontend lock install and benchmark evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from scripts.audit_output import audit_destination, write_audit

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--python', default='.venv-m3/Scripts/python.exe')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--output',type=Path,help='Save fresh evidence outside historical M3')
    mode.add_argument('--record',action='store_true',help='Create acceptance once; refuse overwrite')
    args = parser.parse_args()
    destination=audit_destination(ROOT/'experiments/m3',record=args.record,output=args.output)
    python = str((ROOT/args.python).resolve())
    report = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'python': args.python,
              'scope': 'Fresh venv and npm ci on same Windows machine; existing PostgreSQL/raw/model artifacts; not a second-machine installation', 'commands': []}
    commands = [([python, '-m', 'pip', 'check'], ROOT),
                ([python, '-m', 'pytest', 'tests', 'backend/tests', '-q'], ROOT),
                ([python, '-m', 'scripts.verify_m1'], ROOT),
                (['npm.cmd', 'ci', '--no-audit', '--no-fund'], ROOT/'frontend'),
                (['npm.cmd', 'run', 'build'], ROOT/'frontend')]
    try:
        for command, cwd in commands:
            result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
            report['commands'].append({'args': command, 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
            if result.returncode:
                raise RuntimeError(f'Command failed: {command}')
        import numpy as np
        rel = json.loads((ROOT/'experiments/m3/latest.json').read_text())['path']
        benchmark = json.loads((ROOT/rel/'benchmark.json').read_text())
        for path, digest in benchmark['hashes'].items():
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest, path
        assert {r['model'] for r in benchmark['results']} == {'popular', 'content', 'itemcf'}
        assert all([r['support'] for r in m['rows']] == [1, 3, 5] for m in benchmark['results'])
        for model in benchmark['results']:
            for row in model['rows']:
                values = row['latency_ms']
                assert len(values) == row['calls'] == row['users'] * benchmark['protocol']['repeats']
                assert row['users'] == 125 and row['warmup_calls'] == 125
                assert all(v > 0 for v in values)
                assert float(np.percentile(values, 95)) == row['p95_ms']
                assert float(np.percentile(values, 50)) == row['p50_ms']
        report['benchmark_validated'] = rel
        report['status'] = 'passed'
    except Exception as exc:
        report['status'] = 'failed'
        report['error'] = str(exc)
        raise
    finally:
        write_audit(destination, report)
    print('M3: fresh environment checks, frontend lock install/build and benchmark audit passed')


if __name__ == '__main__':
    main()
