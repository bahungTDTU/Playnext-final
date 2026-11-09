"""Run F3 sequentially under fixed resource caps, with all-seed lock before test."""
import argparse
import importlib.metadata
from pathlib import Path
import platform
import re
import sys
from scripts.f1_common import ROOT, sha, now, save
from scripts.prepare_f3 import read, inspect_inputs, write_new
from scripts.f3_common import lock_all, require_lock, hashes, validate_plan
from scripts.monitor_f1 import measured


def run(run_id, config, python):
    if not re.fullmatch(r'f3-[a-z0-9-]{3,80}', run_id):
        raise ValueError('Unsafe F3 run ID')
    folder = ROOT / 'output/final/f3' / run_id
    folder.mkdir(parents=True, exist_ok=False)
    state = {'run_id': run_id, 'created_at_utc': now(), 'status': 'running', 'serving_activation': False}
    save(folder / 'manifest.json', state)
    try:
        plan = read(config)
        input_audit = validate_plan(plan)
        write_new(folder / 'plan.json', plan)
        sources = ['ml/run_f3.py', 'scripts/run_f3.py', 'scripts/f3_common.py', 'scripts/audit_f3.py',
                   'scripts/report_f3.py', 'scripts/monitor_f1.py', 'scripts/f1_common.py',
                   'scripts/prepare_f3.py', 'scripts/survey_data.py']
        write_new(folder / 'execution.json', {'created_at_utc': now(), 'plan_sha256': sha(config),
                  'source_pins': {name: sha(ROOT / name) for name in sources}, 'input_audit': input_audit,
                  'python': platform.python_version(), 'platform': platform.platform(),
                  'worker_python': python.relative_to(ROOT).as_posix(),
                  'runner_policy': 'Each worker gates resource availability again; sequential train42/43/44, immutable global lock, evaluate42/43/44, independent audits and report.'})
        def worker(label, module, args):
            print('Starting ' + label, flush=True)
            result = measured([str(python), '-m', module, '--run', str(folder), *args],
                              folder / 'processes' / label, plan['budgets'], size_paths=(folder,))
            # Reused monitor has historical ETL wording; explicitly label this workload.
            result['scope'] = 'F3 worker process tree, sampled; not isolated per-model RAM, not API latency'
            result['limits'] = ['Sampling can miss spikes; summed RSS may double-count shared pages.',
                                'Launcher excluded; source hashes/fixtures are separate evidence.',
                                'ETL/Python/JVM field names are inherited monitor schema, not a new Spark workload.']
            save(folder / 'processes' / label / 'monitor.json', result)
            if result['status'] != 'passed':
                raise RuntimeError(label + ': ' + result['status'] + ' ' + str(result.get('breach')))
        for seed in plan['seeds']:
            worker(f'train-{seed}', 'ml.run_f3', ['--phase', 'train', '--seed', str(seed)])
        lock_all(folder, plan)
        for seed in plan['seeds']:
            worker(f'evaluate-{seed}', 'ml.run_f3', ['--phase', 'evaluate', '--seed', str(seed)])
        for seed in plan['seeds']:
            worker(f'audit-{seed}', 'scripts.audit_f3', ['--seed', str(seed)])
        require_lock(folder, plan)
        validate_plan(plan)
        worker('report', 'scripts.report_f3', [])
        audits = [read(folder / f'audit-seed{s}.json') for s in plan['seeds']]
        state.update(status='completed', completed_at_utc=now(), plan_sha256=sha(config),
                     predictions=sum(r['predictions'] for r in audits), metric_rows=sum(r['metric_rows'] for r in audits),
                     audit_seeds=plan['seeds'], all_seeds_lock_sha256=sha(folder / 'all-seeds-lock.json'))
        save(folder / 'manifest.json', state)
        write_new(folder / 'acceptance.json', {'status': 'passed_offline_f3', 'at_utc': now(),
                  'files': hashes(folder), 'limits': ['Development evaluation, not untouched final test.',
                  'No serving activation, API/browser/load tests or independent-machine acceptance.']})
        print('Completed ' + run_id, flush=True)
    except Exception as exc:
        state.update(status='failed', failed_at_utc=now(), error=str(exc))
        save(folder / 'manifest.json', state)
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-id', required=True)
    p.add_argument('--config', type=Path, default=Path('configs/final/f3.json'))
    p.add_argument('--python', type=Path, default=Path('.venv-semantic/Scripts/python.exe'))
    a = p.parse_args()
    run(a.run_id, ROOT / a.config, (ROOT / a.python).resolve())
