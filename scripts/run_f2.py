"""Measured compact F2 build -> independent audit -> atomic publish; no training/pointers."""
import argparse
import json
from pathlib import Path
import re
import sys

from scripts.f1_common import ROOT, sha, save, now
from scripts.build_f2 import validate_plan
from scripts.monitor_f1 import measured


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def run(run_id, config, replay_of=None):
    if not re.fullmatch(r'f2-[a-z0-9-]{3,80}', run_id):
        raise ValueError('Expected safe f2- run ID')
    config = Path(config).resolve()
    plan = read(config)
    validate_plan(plan)
    report = ROOT / 'experiments/final' / run_id
    output = ROOT / 'data/processed/final/f2' / run_id
    stage = output.with_name(output.name + '.incomplete')
    if any(p.exists() for p in (report, output, stage)):
        raise ValueError('Run namespace exists; choose a fresh ID')
    report.mkdir(parents=True)
    save(report / 'config.json', plan)
    state = {'schema_version': 'f2-run.1', 'run_id': run_id, 'status': 'running', 'created_at_utc': now(),
             'dataset_id': plan['dataset_id'], 'config_sha256': sha(config), 'replay_of': replay_of,
             'output': output.relative_to(ROOT).as_posix(), 'serving_activation': False}
    save(report / 'manifest.json', state)
    try:
        monitor = measured([sys.executable, '-m', 'scripts.build_f2', '--config', str(config),
                            '--output', str(stage), '--report', str(report)],
                           report / 'build-process', plan['budgets'], size_paths=(stage, report))
        if monitor['status'] != 'passed':
            raise RuntimeError('F2 compact worker ' + monitor['status'])
        from scripts.audit_f2 import audit_dataset
        audit = audit_dataset(stage, plan)
        if replay_of:
            if not re.fullmatch(r'f2-[a-z0-9-]{3,80}', replay_of):
                raise ValueError('Unsafe replay ID')
            previous = ROOT / 'data/processed/final/f2' / replay_of
            previous_manifest = read(previous / 'manifest.json')
            assert previous_manifest['status'] == 'completed'
            audit_dataset(previous, plan)
            if read(stage / 'manifest.json')['files'] != previous_manifest['files']:
                raise RuntimeError('Replay payload hashes differ')
            audit['replay_payload_hashes_exact'] = True
        save(report / 'audit.json', {**audit, 'checked_at_utc': now()})
        manifest = read(stage / 'manifest.json')
        manifest.update(status='completed', published_at_utc=now())
        save(stage / 'manifest.json', manifest)
        stage.rename(output)
        state.update(status='completed', completed_at_utc=now(),
                     dataset_manifest_sha256=sha(output / 'manifest.json'), payload_files=len(manifest['files']),
                     output_bytes=sum(p.stat().st_size for p in output.rglob('*') if p.is_file()),
                     audit_sha256=sha(report / 'audit.json'))
        save(report / 'manifest.json', state)
        print(f'{run_id}: passed independent audit and resource gates; published {len(manifest["files"])} payload files')
    except Exception as e:
        state.update(status='failed', failed_at_utc=now(), error=str(e))
        save(report / 'manifest.json', state)
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-id', required=True)
    p.add_argument('--config', type=Path, default=Path('configs/final/f2-l.json'))
    p.add_argument('--replay-of')
    a = p.parse_args()
    run(a.run_id, ROOT / a.config, a.replay_of)
