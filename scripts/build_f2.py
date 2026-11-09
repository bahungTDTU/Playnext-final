"""Prepare an unpublished F2 dataset/context; launcher audits/resources gate before publish."""
import argparse
from collections import Counter
import json
from pathlib import Path
import platform
import time

from scripts.f1_common import ROOT, sha, save, now


def validate_plan(plan):
    if (plan['schema_version'] != 'f2-plan.1' or plan['protocol_version'] != 'v1' or
            plan['split_ratios'] != [.7, .15, .15] or plan['support_levels'] != [1, 3, 5] or
            plan['k'] != 10 or plan['features'] != ['tags', 'genres'] or
            plan['candidates']['mode'] != 'full catalog' or plan['namespace']['serving_activation']):
        raise ValueError('Unsupported F2 protocol/feature/candidate contract')
    seeds = plan['split_seeds']
    if not seeds or len(set(seeds)) != len(seeds) or any(type(s) is not int for s in seeds):
        raise ValueError('Split seeds must be unique integers')
    for relative, expected in plan['code_parent'].items():
        if sha(ROOT / relative) != expected:
            raise ValueError('Protected parent code/lock changed: ' + relative)


def build(config, destination, report):
    from ml.final_context import load_f1_compact, seed_payload, write_seed
    start = time.perf_counter()
    config, destination, report = Path(config), Path(destination), Path(report)
    plan = json.loads(config.read_text(encoding='utf-8'))
    validate_plan(plan)
    if destination.exists():
        raise ValueError('Staging exists; never append/rewrite an interrupted dataset')
    value, users, games, histories = load_f1_compact(plan)
    destination.mkdir(parents=True)
    save(destination / 'config.json', plan)
    save(destination / 'users.json', users)
    save(destination / 'games.json', value['games'])
    with (destination / 'interactions.jsonl').open('w', encoding='utf-8', newline='\n') as handle:
        for row in value['interactions']:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n')
    summaries = {}
    for seed in plan['split_seeds']:
        payload = seed_payload(users, games, histories, seed)
        write_seed(destination / f'contexts/seed{seed}', payload)
        summaries[str(seed)] = payload['summary']
        print(f'seed{seed}: train={len(payload["train_users"])}, catalog={len(payload["catalog"])}, pairs={payload["matrix"].nnz}', flush=True)
        del payload
    files = {p.relative_to(destination).as_posix(): sha(p) for p in sorted(destination.rglob('*')) if p.is_file()}
    save(destination / 'manifest.json', {
        'schema_version': 'f2-dataset.1', 'status': 'prepared', 'created_at_utc': now(),
        'dataset_id': plan['dataset_id'], 'protocol_version': plan['protocol_version'],
        'purpose': plan['purpose'], 'source_pins': plan['source']['pins'],
        'config_sha256': sha(config), 'files': files, 'serving_activation': False,
        'code_hashes': {p: sha(ROOT / p) for p in ('ml/final_context.py', 'ml/data.py', 'scripts/build_f2.py')},
        'runtime': {'python': platform.python_version(), 'platform': platform.platform()}})
    save(report / 'data-summary.json', {
        'users': len(users), 'items': len(games), 'positive_pairs': len(value['interactions']),
        'history_histogram': dict(sorted(Counter(map(len, histories.values())).items())),
        'sparsity': 1 - len(value['interactions']) / (len(users) * len(games)),
        'source_quality': value['quality'], 'seeds': summaries,
        'build_seconds': time.perf_counter() - start,
        'limits': ['Compact export was read back from accepted F1 Parquet; no fresh Spark job or raw collect.',
                   'No feature/model fit, hyperparameter selection, ranking metrics or serving activation.']})


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('config', 'output', 'report'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    build(ROOT / a.config, ROOT / a.output, ROOT / a.report)
