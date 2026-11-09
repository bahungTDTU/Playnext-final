"""Read-only integrity and phase-order verification of a completed F3 run.

Stored independent reconstruction/replay evidence is verified by hash here;
this command does not refit models or repeat the expensive ranking audit.
"""
import argparse
from datetime import datetime
from pathlib import Path
import json
from scripts.f1_common import ROOT, GIB, sha
from scripts.prepare_f3 import read, checked, write_new
from scripts.f3_common import execution_plan, require_lock


def verify(run):
    run = Path(run).resolve()
    acceptance = read(run / 'acceptance.json')
    if acceptance['status'] != 'passed_offline_f3':
        raise ValueError('F3 acceptance is missing or failed')
    for name, expected in acceptance['files'].items():
        checked(run, name, expected)
    actual = {p.relative_to(run).as_posix() for p in run.rglob('*') if p.is_file()}
    if actual != set(acceptance['files']) | {'acceptance.json'}:
        raise ValueError('Run inventory differs from accepted files')
    plan = execution_plan(run)
    lock = require_lock(run, plan)
    manifest = read(run / 'manifest.json')
    if manifest['status'] != 'completed' or manifest['serving_activation'] is not False:
        raise ValueError('Run is not completed offline')
    if manifest['all_seeds_lock_sha256'] != sha(run / 'all-seeds-lock.json'):
        raise ValueError('Global lock changed')
    audits = []
    monitors = []
    for seed in plan['seeds']:
        audits.append(read(run / f'audit-seed{seed}.json'))
        start = read(run / f'seed{seed}/evaluation/started.json')
        if datetime.fromisoformat(start['at_utc']) < datetime.fromisoformat(lock['locked_at_utc']):
            raise ValueError('Evaluation precedes global lock')
    labels = [f'{phase}-{seed}' for phase in ('train', 'evaluate', 'audit') for seed in plan['seeds']] + ['report']
    budgets = plan['budgets']
    for label in labels:
        m = read(run / 'processes' / label / 'monitor.json')
        if not (m['status'] == 'passed' and m['exit_code'] == 0 and m['breach'] is None and
                min(m['gate_ram_gib']) >= budgets['ram_available_min_gib_before_launch'] and
                m['gate_disk_gib'] >= budgets['disk_free_min_gib'] and
                m['min_available_gib'] >= budgets['ram_available_abort_below_gib'] and
                m['peak_tree_rss_bytes'] <= budgets['process_tree_rss_max_gib'] * GIB and
                m['elapsed_seconds'] <= budgets['stage_timeout_seconds'] and
                m['max_output_temp_bytes_observed'] <= budgets['output_and_temp_max_gib'] * GIB):
            raise ValueError('Resource/exit gate failed: ' + label)
        monitors.append(m)
    if not all(a['status'] == 'passed' for a in audits):
        raise ValueError('Independent audit not passed')
    predictions = sum(a['predictions'] for a in audits)
    if predictions != manifest['predictions'] or sum(a['trial_count'] for a in audits) != sum(plan['trial_counts_per_seed'].values()) * len(plan['seeds']):
        raise ValueError('Prediction/trial totals mismatch')
    return {'status': 'passed_readonly_integrity', 'run_id': manifest['run_id'],
            'accepted_files': len(acceptance['files']), 'predictions': predictions,
            'metric_rows': sum(a['metric_rows'] for a in audits), 'selection_trials': sum(a['trial_count'] for a in audits),
            'interval_rows': sum(a['interval_rows'] for a in audits),
            'worker_seconds': sum(m['elapsed_seconds'] for m in monitors),
            'peak_sampled_worker_tree_rss_mib': max(m['peak_tree_rss_bytes'] for m in monitors)/2**20,
            'minimum_host_available_gib': min(m['min_available_gib'] for m in monitors),
            'serving_activation': False,
            'limits': ['This check verifies saved replay/audit evidence; no fresh refit or ranking replay.',
                       'Worker timings/RSS are not API latency or isolated per-model peak RAM.',
                       'Development evaluation; F4-F7/M5/M6 and independent-machine acceptance remain open.']}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    run = (ROOT / a.run).resolve()
    result = verify(run)
    if a.output:
        destination = (ROOT / a.output).resolve()
        if destination.is_relative_to(run):
            raise ValueError('Reverification output must be outside immutable accepted run')
        destination.parent.mkdir(parents=True, exist_ok=True)
        write_new(destination, result)
    print(json.dumps(result, indent=2))
