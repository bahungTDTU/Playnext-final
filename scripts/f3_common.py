"""F3 immutable execution and all-seed selection-lock contracts (stdlib only)."""
from pathlib import Path
from scripts.f1_common import ROOT, sha, now
from scripts.prepare_f3 import read, checked, write_new


def validate_plan(plan):
    """Allow one documented capacity revision, never a search/data/protocol change."""
    from copy import deepcopy
    from scripts.prepare_f3 import inspect_inputs
    if 'capacity_revision' not in plan:
        return inspect_inputs(plan)
    revision = plan['capacity_revision']
    parent = read(checked(ROOT, revision['parent_plan'], revision['parent_sha256']))
    checked(ROOT, revision['diagnosis'], revision['diagnosis_sha256'])
    comparable = deepcopy(plan)
    comparable.pop('capacity_revision')
    cap = comparable['search']['association']['max_candidates']
    comparable['search']['association']['max_candidates'] = parent['search']['association']['max_candidates']
    if comparable != parent or not isinstance(cap, int) or not 200000 < cap <= 300000:
        raise ValueError('Capacity revision changed search/data/protocol or exceeded declared cap')
    audit = inspect_inputs(parent)
    audit['capacity_revision'] = {'original_max_candidates': 200000, 'effective_max_candidates': cap,
                                 'search_grid_unchanged': True, 'diagnosis_sha256': revision['diagnosis_sha256']}
    return audit


def hashes(folder):
    return {p.relative_to(folder).as_posix(): sha(p) for p in sorted(folder.rglob('*')) if p.is_file()}


def execution_plan(run):
    execution = read(run / 'execution.json')
    if sha(run / 'plan.json') != execution['plan_sha256']:
        raise ValueError('Execution plan changed')
    plan = read(run / 'plan.json')
    for name, expected in {**plan['pins'], **execution['source_pins']}.items():
        checked(ROOT, name, expected)
    return plan


def lock_all(run, plan):
    receipts = {}
    for seed in plan['seeds']:
        path = run / f'seed{seed}' / 'train'
        receipt = read(path / 'complete.json')
        if receipt['seed'] != seed or receipt['plan_sha256'] != sha(run / 'plan.json'):
            raise ValueError('Training receipt context mismatch')
        if (run / f'seed{seed}' / 'evaluation').exists():
            raise ValueError('Evaluation started before all-seed lock')
        for name, expected in receipt['files'].items():
            checked(path, name, expected)
        receipts[str(seed)] = {'receipt_sha256': sha(path / 'complete.json'), 'files': receipt['files']}
    lock = {'locked_at_utc': now(), 'plan_sha256': sha(run / 'plan.json'),
            'execution_sha256': sha(run / 'execution.json'), 'seeds': receipts}
    write_new(run / 'all-seeds-lock.json', lock)
    return lock


def require_lock(run, plan):
    lock = read(run / 'all-seeds-lock.json')
    if (set(lock['seeds']) != set(map(str, plan['seeds'])) or
            lock['plan_sha256'] != sha(run / 'plan.json') or
            lock['execution_sha256'] != sha(run / 'execution.json')):
        raise ValueError('Incomplete or changed global selection lock')
    for seed, value in lock['seeds'].items():
        folder = run / f'seed{seed}' / 'train'
        if sha(folder / 'complete.json') != value['receipt_sha256']:
            raise ValueError('Changed training receipt')
        for name, expected in value['files'].items():
            checked(folder, name, expected)
    return lock
