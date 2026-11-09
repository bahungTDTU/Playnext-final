"""Bounded S/M/L stage: independent reference -> Spark -> resource/parity gates -> publish."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import subprocess
from scripts.f1_common import ROOT, save, sha, safe_run_id, now, verify_conversion
from scripts.monitor_f1 import measured


def compare(reference_path, spark_path):
    a = json.loads(Path(reference_path).read_text(encoding='utf-8'))
    b = json.loads(Path(spark_path).read_text(encoding='utf-8'))
    checks = {key: a[key] == b.get(key) for key in a}
    if set(a) != set(b):
        checks['keys'] = False
    return {'status': 'passed' if all(checks.values()) else 'failed', 'exact': checks,
            'users': len(a['users']), 'items': len(a['games']), 'interactions': len(a['interactions']),
            'reference_sha256': sha(reference_path), 'spark_sha256': sha(spark_path)}


def run(run_id, conversion, plan_path, restart_of=None, docker_image=None):
    safe_run_id(run_id)
    plan = json.loads(Path(plan_path).read_text(encoding='utf-8'))
    report = ROOT / 'experiments/final' / run_id
    stage = ROOT / 'data/processed/final/f1' / (run_id + '.incomplete')
    completed = stage.with_name(run_id)
    if any(p.exists() for p in (report, stage, completed)):
        raise ValueError('Run namespace already exists; choose a fresh run-id (never overwrite a failed run)')
    report.mkdir(parents=True)
    save(report / 'plan.json', plan)
    state = {'schema_version': 'f1-run.1', 'run_id': run_id, 'status': 'running',
             'created_at_utc': now(), 'dataset_id': plan['source']['dataset_id'],
             'conversion': str(Path(conversion).relative_to(ROOT)), 'conversion_sha256': sha(Path(conversion) / 'manifest.json'),
             'plan_sha256': sha(report / 'plan.json'), 'restart_of': restart_of,
             'serving_activation': False}
    state['sampling_stage'] = plan['source'].get('active_stage', 'S')
    if docker_image:
        state['runtime_override'] = {'kind': 'Docker Linux fallback', 'image': docker_image,
                                     'reason': 'Native Windows Hadoop filesystem failure', 'memory': '2g', 'cpus': 2}
    save(report / 'manifest.json', state)
    try:
        c = verify_conversion(conversion)
        if c['status'] != 'completed' or c['plan_sha256'] != __import__('scripts.f1_common', fromlist=['signature']).signature(plan):
            raise ValueError('Conversion config/status mismatch')
        # Pure stdlib oracle in a separate measured subprocess, same input chunks.
        ref = measured([sys.executable, '-m', 'scripts.reference_f1', '--conversion', str(conversion),
                        '--output', str(report / 'reference.json')], report / 'reference-process', plan['budgets'],
                       size_paths=(conversion, report), require_gate=False)
        if ref['status'] != 'passed':
            raise RuntimeError('Reference failed')
        callback = None
        if docker_image:
            image = json.loads(subprocess.check_output(['docker', 'image', 'inspect', docker_image]))[0]['Id']
            state['runtime_override']['image_id'] = image
            stage.mkdir(parents=True)
            (report / 'spark').mkdir()
            container = 'playnext-' + run_id
            command = ['docker', 'run', '--rm', '--name', container, '--network', 'none',
                       '--memory', '2g', '--memory-swap', '2g', '--cpus', '2',
                       '--mount', f'type=bind,source={conversion},target=/inputs,readonly',
                       '--mount', f'type=bind,source={report},target=/reports',
                       '--mount', f'type=bind,source={stage},target=/output',
                       image, '--plan', '/reports/plan.json', '--conversion', '/inputs',
                       '--output', '/output/parquet', '--report-dir', '/reports/spark']
            callback = lambda: subprocess.run(['docker', 'stop', '--time', '3', container], capture_output=True)
        else:
            command = [str(ROOT / '.venv-bigdata/Scripts/python.exe'), '-m', 'scripts.spark_f1',
                       '--plan', str(report / 'plan.json'), '--conversion', str(conversion),
                       '--output', str(stage), '--report-dir', str(report / 'spark')]
        worker = measured(command, report / 'spark-process', plan['budgets'],
                          size_paths=(conversion, report, stage), abort_callback=callback)
        if worker['status'] != 'passed':
            raise RuntimeError('Spark ' + worker['status'])
        if docker_image:
            memory = json.loads((report / 'spark/linux-memory.json').read_text(encoding='utf-8'))
            if not memory['samples'] or memory['peak_tree_rss_bytes'] > plan['budgets']['process_tree_rss_max_gib'] * 1024 ** 3:
                raise RuntimeError('Actual Linux process RSS gate failed before publish')
            if memory.get('breach') or memory.get('status', 'passed') != 'passed':
                raise RuntimeError('Linux resource monitor failed before publish')
        parity = compare(report / 'reference.json', report / 'spark/canonical.json')
        if restart_of:
            previous = ROOT / 'experiments/final' / safe_run_id(restart_of)
            parity['restart_canonical_exact'] = json.loads((previous / 'spark/canonical.json').read_text(encoding='utf-8')) == json.loads((report / 'spark/canonical.json').read_text(encoding='utf-8'))
            if not parity['restart_canonical_exact']:
                parity['status'] = 'failed'
        save(report / 'parity.json', parity)
        if parity['status'] != 'passed':
            raise RuntimeError('Exact reference/restart parity failed')
        output_hashes = {p.relative_to(stage).as_posix(): sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
        if not output_hashes or not any(k.endswith('.parquet') for k in output_hashes):
            raise RuntimeError('No Parquet output')
        state.update(status='completed', finished_at_utc=now(), outputs=output_hashes,
                     output_bytes=sum(p.stat().st_size for p in stage.rglob('*') if p.is_file()),
                     parity=parity, output=str(completed.relative_to(ROOT)))
        save(stage / 'manifest.json', state)
        stage.rename(completed)
        save(report / 'manifest.json', state)
        print(json.dumps({'run_id': run_id, 'status': 'completed', 'parity': parity}, indent=2))
    except Exception as e:
        state.update(status='failed', failed_at_utc=now(), error=str(e))
        save(report / 'manifest.json', state)
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-id', required=True)
    p.add_argument('--conversion', type=Path, required=True)
    p.add_argument('--plan', type=Path, default=Path('configs/final/f1-pilot.json'))
    p.add_argument('--restart-of')
    p.add_argument('--docker-image', help='Pinned local image; no raw, secrets or DB mounted')
    a = p.parse_args()
    run(a.run_id, (ROOT / a.conversion).resolve(), (ROOT / a.plan).resolve(), a.restart_of, a.docker_image)
