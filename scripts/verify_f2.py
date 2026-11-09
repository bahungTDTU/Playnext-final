"""Accept F2 published context, replay, runtime and historical evidence read-only."""
import argparse
import json
from pathlib import Path
import re

from scripts.f1_common import ROOT, sha, save, now, GIB


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def verify(evidence, record=False):
    from scripts.verify_f1_scale import verify as verify_f1
    from scripts.audit_f2 import audit_dataset
    from ml.final_context import load_training_context
    evidence = Path(evidence)
    inputs = read(evidence / 'acceptance-inputs.json')
    prior = verify_f1(ROOT / inputs['previous_acceptance'])
    frozen = read(evidence / 'frozen-plan.json')
    plan = read(ROOT / frozen['plan'])
    assert sha(ROOT / frozen['plan']) == frozen['sha256']
    assert plan['source']['pins'] == frozen['source_pins']
    for p, expected in plan['code_parent'].items():
        assert sha(ROOT / p) == expected
    before, after = read(evidence / 'runtime-before.json'), read(evidence / 'runtime-after.json')
    assert before['status'] == after['status'] == 'passed'
    assert before['database'] == after['database'] and before['models_loaded'] == after['models_loaded']
    runtime = read(evidence / 'runtime-final.json')
    assert runtime['status'] == 'passed' and all(c['exit_code'] == 0 for c in runtime['commands'])
    tests = int(re.search(r'(\d+) passed', next(c['stdout'] for c in runtime['commands'] if 'pytest' in c['args'])).group(1))
    assert tests >= 65
    files, runs, payloads = {}, {}, []

    def include(path):
        path = Path(path)
        if path.is_file():
            files[path.relative_to(ROOT).as_posix()] = sha(path)
        else:
            for p in sorted(path.rglob('*')):
                if p.is_file():
                    files[p.relative_to(ROOT).as_posix()] = sha(p)

    for role, run_id in inputs['runs'].items():
        report = ROOT / 'experiments/final' / run_id
        m = read(report / 'manifest.json')
        assert m['status'] == 'completed' and not m['serving_activation']
        assert m['config_sha256'] == frozen['sha256']
        dataset = ROOT / m['output']
        assert sha(dataset / 'manifest.json') == m['dataset_manifest_sha256']
        audit = audit_dataset(dataset, plan)
        recorded = read(report / 'audit.json')
        assert all(recorded[k] == v for k, v in audit.items())
        monitor = read(report / 'build-process/monitor.json')
        assert monitor['status'] == 'passed' and monitor['breach'] is None
        assert min(monitor['gate_ram_gib']) >= 2 and monitor['gate_disk_gib'] >= 8
        assert monitor['min_available_gib'] >= 1.25
        assert monitor['peak_tree_rss_bytes'] <= .5 * GIB and monitor['elapsed_seconds'] <= 180
        assert monitor['max_output_temp_bytes_observed'] <= GIB
        for seed in plan['split_seeds']:
            train = load_training_context(dataset, seed, m['dataset_manifest_sha256'])
            assert len(train['catalog']) == audit['seeds'][str(seed)]['catalog_items']
            assert train['interactions'].nnz == audit['seeds'][str(seed)]['train_pairs']
            assert not ({'cases', 'query', 'validation', 'test'} & set(train))
        payloads.append(read(dataset / 'manifest.json')['files'])
        runs[role] = {'run_id': run_id, 'dataset_manifest_sha256': m['dataset_manifest_sha256'],
                      'payload_files': m['payload_files'], 'output_bytes': m['output_bytes'],
                      'process_seconds': monitor['elapsed_seconds'], 'peak_worker_rss_bytes': monitor['peak_tree_rss_bytes'],
                      'host_min_available_gib': monitor['min_available_gib'], 'audit': audit}
        include(report)
        include(dataset)
    assert len(payloads) == 2 and payloads[0] == payloads[1]
    replay = ROOT / 'experiments/final' / inputs['runs']['replay']
    assert read(replay / 'audit.json')['replay_payload_hashes_exact']
    failed = {}
    for rid in inputs['failed_runs']:
        m = read(ROOT / 'experiments/final' / rid / 'manifest.json')
        assert m['status'] == 'failed' and not (ROOT / m['output']).exists()
        failed[rid] = m['error']
        include(ROOT / 'experiments/final' / rid)
    plot = read(evidence / 'figures/manifest.json')
    assert all(sha(evidence / 'figures' / p) == v for p, v in plot['files'].items())
    for path in sorted(evidence.rglob('*')):
        if path.is_file() and path not in (evidence / 'verification.json', evidence / 'acceptance-manifest.json'):
            include(path)
    include(ROOT / frozen['plan'])
    include(ROOT / inputs['previous_acceptance'] / 'verification.json')
    include(ROOT / inputs['previous_acceptance'] / 'acceptance-manifest.json')
    mpath = evidence / 'acceptance-manifest.json'
    if mpath.exists():
        assert read(mpath)['evidence'] == files, 'Frozen F2 evidence changed'
        assert not record, 'Already accepted; omit --record'
    elif record:
        save(mpath, {'evidence': files, 'source_and_doc_provenance': {p: sha(ROOT / p) for p in inputs['provenance_files']},
                     'policy': 'Immutable evidence; living source/docs may advance with provenance.'})
    else:
        raise ValueError('Acceptance missing; --record once after all checks')
    result = {'schema_version': 'f2-acceptance.1', 'status': 'passed', 'checked_at_utc': now(),
              'scope': 'F2 full-V1 development context with frozen v1 train catalogs/splits/cases/candidates/sparse adapters',
              'tests': tests, 'protected_historical_files': prior['protected_historical_files'],
              'frozen_f1_scale_files': prior['frozen_scale_evidence_files'], 'frozen_evidence_files': len(files),
              'runs': runs, 'failed_runs_preserved': failed, 'replay_payload_hashes_exact': True,
              'next_stage': 'F3 all-model reruns using accepted F2 contexts; validation lock before development-test scoring',
              'serving_activation': False,
              'limits': ['Development evaluation only; historical source/users already explored.',
                         'F1 compact export read from persisted Parquet; no fresh Spark job in F2.',
                         'No model fitting, hyperparameter selection, ranking metrics or new browser/fresh-machine QA.',
                         'Worker RSS sampled0.5s; launcher/audit overhead not included in worker peak.']}
    if record:
        assert not (evidence / 'verification.json').exists()
        save(evidence / 'verification.json', result)
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir', type=Path, required=True)
    p.add_argument('--record', action='store_true')
    a = p.parse_args()
    r = verify(ROOT / a.run_dir, a.record)
    print(json.dumps({k: r[k] for k in ('status', 'tests', 'protected_historical_files', 'frozen_evidence_files',
                                      'replay_payload_hashes_exact', 'next_stage')}, indent=2))
