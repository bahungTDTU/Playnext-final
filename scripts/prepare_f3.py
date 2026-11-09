"""Freeze and audit F3 inputs without importing ML, fitting, or reading query cases.

This is a preparation command, NOT the F3 training/evaluation runner.
Every invocation creates a new receipt directory, including blocked attempts.
"""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import shutil
import time

import psutil
from scripts.f1_common import ROOT, GIB, sha, now


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def checked(root, relative, expected):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()) or sha(path) != expected:
        raise ValueError('Pinned path/hash mismatch: ' + relative)
    return path


def write_new(path, value):
    with path.open('x', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write('\n')


def resource_gate(samples, budgets, at=None):
    """Fail closed for missing, non-finite, future, stale, or low measurements."""
    at = at or datetime.now(timezone.utc)
    reasons = []
    if len(samples) < 3:
        reasons.append('At least three fresh resource samples required')
    for sample in samples:
        try:
            age = (at - datetime.fromisoformat(sample['at_utc'])).total_seconds()
            ram, disk = sample['ram_available_gib'], sample['disk_free_gib']
            if not (0 <= age <= budgets['preflight_max_age_seconds']):
                reasons.append('Stale or future resource sample')
            if not isinstance(ram, (int, float)) or not math.isfinite(ram) or ram < budgets['ram_available_min_gib_before_launch']:
                reasons.append('Insufficient or unknown available RAM')
            if not isinstance(disk, (int, float)) or not math.isfinite(disk) or disk < budgets['disk_free_min_gib']:
                reasons.append('Insufficient or unknown free disk')
        except (KeyError, TypeError, ValueError):
            reasons.append('Invalid resource sample')
    return {'passed': not reasons, 'reasons': sorted(set(reasons)), 'samples': samples}


def inspect_inputs(plan, root=ROOT):
    if plan['schema_version'] != 'f3-plan.1' or plan['seeds'] != [42, 43, 44]:
        raise ValueError('Unsupported F3 schema/seeds')
    if plan['protocol_version'] != 'v1' or plan['k'] != 10 or plan['serving_activation'] is not False:
        raise ValueError('Unsupported protocol/K/activation')
    for relative, expected in plan['pins'].items():
        checked(root, relative, expected)
    source = plan['source']
    # All trust roots must be in the frozen plan, not supplied by the dataset itself.
    for key in ('acceptance', 'acceptance_manifest'):
        if source[key] not in plan['pins']:
            raise ValueError('Unpinned acceptance root')
    verification = read(root / source['acceptance'])
    if verification['status'] != 'passed' or not verification['replay_payload_hashes_exact']:
        raise ValueError('F2 is not accepted with exact replay')
    evidence = read(root / source['acceptance_manifest'])['evidence']
    for relative, expected in evidence.items():
        checked(root, relative, expected)
    manifest_path = source['dataset'] + '/manifest.json'
    if manifest_path not in plan['pins'] or evidence.get(manifest_path) != plan['pins'][manifest_path]:
        raise ValueError('Dataset manifest not pinned by accepted evidence')
    manifest = read(root / manifest_path)
    if manifest['status'] != 'completed' or manifest['dataset_id'] != source['dataset_id'] or manifest['protocol_version'] != plan['protocol_version']:
        raise ValueError('Dataset context mismatch')
    for relative, expected in manifest['files'].items():
        full = source['dataset'] + '/' + relative
        if evidence.get(full) != expected:
            raise ValueError('Payload not covered by acceptance: ' + relative)
        checked(root, full, expected)
    if plan['models'] != ['popular', 'content', 'itemcf', 'bpr', 'hybrid_fixed', 'hybrid_adaptive', 'hybrid_mmr', 'semantic', 'semantic_hybrid', 'association']:
        raise ValueError('Comparator set mismatch')
    m4 = read(root / 'configs/m4.json')
    expected = {key: m4[key] for key in ('neighbors_grid', 'bpr', 'alpha_grid', 'adaptive_a_grid', 'mmr_lambda_grid', 'mmr_pool_size')}
    if plan['search']['advanced'] != expected:
        raise ValueError('Advanced search differs from declared inherited grid')
    semantic = read(root / 'configs/semantic.json')
    expected_semantic = {key: value for key, value in semantic.items() if key not in ('base_runs', 'purpose', 'schema')}
    if plan['search']['semantic'] != expected_semantic:
        raise ValueError('Semantic encoder/search contract mismatch')
    course = read(root / 'configs/course-study.json')
    if plan['search']['association'] != course['association'] or plan['bootstrap'] != course['bootstrap']:
        raise ValueError('Association/bootstrap contract mismatch')
    for name, expected_hash in semantic['files'].items():
        relative = 'artifacts/encoders/all-MiniLM-L6-v2/' + name
        if plan['pins'].get(relative) != expected_hash:
            raise ValueError('Encoder not pinned')
    grid = plan['search']['advanced']
    bpr = grid['bpr']
    counts = {'itemcf': len(grid['neighbors_grid']),
              'bpr': len(bpr['dimensions']) * len(bpr['regularizations']) * len(bpr['epochs']),
              'hybrid_fixed': len(grid['alpha_grid']), 'hybrid_adaptive': len(grid['adaptive_a_grid']),
              'hybrid_mmr': len(grid['mmr_lambda_grid']),
              'semantic_hybrid': len(semantic['alpha_grid']),
              'association': len(course['association']['min_count_grid']) * len(course['association']['min_confidence_grid'])}
    if counts != plan['trial_counts_per_seed']:
        raise ValueError('Search budget mismatch')
    return {'accepted_evidence_files': len(evidence), 'dataset_payload_files': len(manifest['files']),
            'plan_pins': len(plan['pins']), 'trial_counts_per_seed': counts,
            'total_selection_trials': sum(counts.values()) * len(plan['seeds']),
            'query_cases_parsed': False, 'model_fitting': False}


def prepare(config, output, root=ROOT):
    config, output = Path(config), Path(output)
    if not output.resolve().is_relative_to((root / 'output/final/f3').resolve()):
        raise ValueError('Receipt must stay under output/final/f3')
    # Refuse reuse even for failed/blocked receipts.
    output.mkdir(parents=True, exist_ok=False)
    try:
        plan = read(config)
        audit = inspect_inputs(plan, root)
        samples = []
        for index in range(3):
            samples.append({'at_utc': now(), 'ram_available_gib': psutil.virtual_memory().available / GIB,
                            'disk_free_gib': shutil.disk_usage(root).free / GIB})
            if index < 2:
                time.sleep(1)
        gate = resource_gate(samples, plan['budgets'])
        write_new(output / 'frozen-plan.json', plan)
        result = {'schema_version': 'f3-preparation.1', 'at_utc': now(),
                  'status': 'prepared' if gate['passed'] else 'blocked_resources',
                  'plan_sha256': sha(config), 'frozen_plan_sha256': sha(output / 'frozen-plan.json'),
                  'input_audit': audit, 'resource_gate': gate,
                  'execution': {'training': 'NOT RUN', 'validation_selection': 'NOT RUN',
                                'development_test': 'NOT RUN', 'serving_activation': False},
                  'next_step': 'Implement/test F3 staged runner; fresh monitored resource gate before every worker. Lock all three seeds before any development-test scoring.',
                  'limits': ['This receipt is preparation only, never model or full F3 acceptance.',
                             'A prepared receipt is not a reservation of RAM or authorization to skip a fresh launch gate.',
                             'Payloads are checked by streaming hashes; query cases are not parsed.']}
        write_new(output / 'preparation.json', result)
        return result
    except Exception as exc:
        write_new(output / 'failure.json', {'at_utc': now(), 'status': 'failed', 'error': str(exc), 'model_fitting': False})
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('configs/final/f3.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = prepare(ROOT / args.config, ROOT / args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['resource_gate']['passed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
