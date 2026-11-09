"""Read-only acceptance of M/L ETL, actual Linux memory and preserved S/model evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import re

from scripts.f1_common import ROOT, GIB, sha, signature, save, now, verify_conversion, chunks_rows
from scripts.run_f1 import compare
from scripts.verify_f1 import verify as verify_s


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def verify(evidence, record=False):
    evidence = Path(evidence)
    inputs = read(evidence / 'acceptance-inputs.json')
    previous = verify_s(ROOT / inputs['previous_acceptance'])
    frozen = read(evidence / 'frozen-plans.json')
    environment = read(evidence / 'environment.json')
    base_plan = read(ROOT / 'configs/final/f1-pilot.json')
    assert sha(ROOT / inputs['previous_acceptance'] / 'verification.json') == frozen['parent']['S_acceptance']
    assert sha(ROOT / 'configs/final/f1-pilot.json') == frozen['parent']['base_plan']
    assert read(evidence / 'guard-smoke/verification.json')['status'] == 'passed'
    guard = read(evidence / 'guard-smoke/linux-memory.json')
    assert guard['breach'] == 'process tree RSS budget' and guard['status'] == 'aborted'
    assert guard['cgroup_version'] in (1, 2) and guard['cgroup_peak_bytes'] > 0
    assert guard['cgroup_limit_bytes'] == 128 * 1024 ** 2
    assert read(evidence / 'guard-smoke/verification.json')['exit_code'] == 86
    context = ROOT / environment['context']
    context_manifest = read(context / 'context-manifest.json')
    assert sha(context / 'context-manifest.json') == environment['context_sha256']
    assert all(sha(context / k) == v for k, v in context_manifest['files'].items())
    backups = read(evidence / 'source-before/manifest.json')
    previous_provenance = {k.replace('\\', '/'): v for k, v in read(
        ROOT / inputs['previous_acceptance'] / 'acceptance-manifest.json')['source_and_doc_provenance'].items()}
    for name, expected in backups.items():
        assert sha(evidence / 'source-before' / name) == expected
        assert previous_provenance['scripts/' + name] == expected
    before = read(evidence / 'runtime-before.json')
    after = read(evidence / 'runtime-after.json')
    runtime = read(evidence / 'runtime-final.json')
    assert before['status'] == after['status'] == runtime['status'] == 'passed'
    assert before['database'] == after['database'] and before['models_loaded'] == after['models_loaded']
    assert all(c['exit_code'] == 0 for c in runtime['commands'])
    test_output = next(c['stdout'] for c in runtime['commands'] if 'pytest' in c['args'])
    test_count = int(re.search(r'(\d+) passed', test_output).group(1))
    assert test_count >= 54
    files = {}

    def include(path):
        path = Path(path)
        if path.is_file():
            files[path.relative_to(ROOT).as_posix()] = sha(path)
        else:
            for child in sorted(path.rglob('*')):
                if child.is_file():
                    files[child.relative_to(ROOT).as_posix()] = sha(child)

    summaries, canonical = {}, {}
    original_conversion = verify_conversion(ROOT / inputs['previous_conversion'])
    for stage, config in inputs['plans'].items():
        plan_path = ROOT / config
        plan = read(plan_path)
        assert sha(plan_path) == frozen['plans'][stage]
        assert plan['parent_sha256'] == frozen['parent'] and plan['source']['active_stage'] == stage
        for key in ('sha256', 'sampling', 'sampling_seed', 'sizes_users', 'label', 'features',
                    'forbidden_features', 'metadata_duplicate_policy', 'timestamp'):
            assert plan['source'][key] == base_plan['source'][key], key
        assert plan['budgets'] == base_plan['budgets']
        for kind in ('reviews', 'metadata'):
            assert sha(ROOT / plan['source'][kind]) == plan['source']['sha256'][kind]
        conversion = ROOT / inputs['conversions'][stage]
        manifest = verify_conversion(conversion)
        assert manifest['status'] == 'completed' and manifest['plan_sha256'] == signature(plan)
        assert manifest['sampling_stage'] == stage
        # Every raw observation is still projected, including negatives and duplicate user rows.
        for kind in ('metadata', 'users', 'reviews'):
            assert manifest['chunks'][kind] == original_conversion['chunks'][kind]
        raw_users = sorted({r['user_id'] for r in chunks_rows(conversion, manifest, 'users')
                            if r['user_id']})
        selected = sorted(r['user_id'] for r in chunks_rows(conversion, manifest, 'selected'))
        expected = sorted(random.Random(plan['source']['sampling_seed']).sample(
            raw_users, min(len(raw_users), plan['source']['sizes_users'][stage])))
        assert selected == expected and len(set(selected)) == len(selected)
        assert len(selected) == manifest['selected_users'] == plan['source']['sizes_users'][stage]
        include(conversion)
        include(plan_path)

    for role, run_id in inputs['runs'].items():
        report = ROOT / 'experiments/final' / run_id
        manifest = read(report / 'manifest.json')
        stage = manifest['sampling_stage']
        assert manifest['status'] == 'completed' and not manifest['serving_activation']
        assert manifest['runtime_override']['image_id'] == environment['image_id']
        assert read(report / 'plan.json') == read(ROOT / inputs['plans'][stage])
        assert manifest['conversion_sha256'] == sha(ROOT / inputs['conversions'][stage] / 'manifest.json')
        output = ROOT / manifest['output']
        assert output.exists() and not output.with_name(output.name + '.incomplete').exists()
        for name, expected in manifest['outputs'].items():
            path = output / name
            assert path.resolve().is_relative_to(output.resolve()) and sha(path) == expected
            if path.suffix == '.parquet':
                with path.open('rb') as handle:
                    assert handle.read(4) == b'PAR1'
                    handle.seek(-4, 2)
                    assert handle.read(4) == b'PAR1'
        parity = compare(report / 'reference.json', report / 'spark/canonical.json')
        assert parity['status'] == read(report / 'parity.json')['status'] == 'passed'
        assert len(parity['exact']) == 8 and all(parity['exact'].values())
        value = read(report / 'spark/canonical.json')
        canonical[role] = value
        conversion = ROOT / inputs['conversions'][stage]
        converted = verify_conversion(conversion)
        selected = sorted(hashlib.sha256(('ucsd-steam-v1:' + r['user_id']).encode()).hexdigest()
                          for r in chunks_rows(conversion, converted, 'selected'))
        assert value['users'] == selected
        etl = read(report / 'spark/etl.json')
        assert etl['status'] == 'completed' and etl['spark'] == '4.0.4'
        assert etl['java'] == '17.0.15' and etl['python'] == '3.11.17'
        assert etl['conf']['spark.master'] == 'local[2]'
        assert etl['tables']['interactions']['rows'] == parity['interactions']
        assert etl['tables']['users']['rows'] == parity['users']
        assert etl['tables']['games']['rows'] == parity['items']
        assert all(t['parquet_files'] <= 2 for t in etl['tables'].values())
        schema = {f['name']: f['type'] for f in etl['tables']['interactions']['schema']['fields']}
        assert schema['positive'] == 'boolean' and schema['posted_date'] == 'date'
        plans = read(report / 'spark/plans.json')
        assert 'Window' in plans['games']
        assert all(token in plans['interactions'] for token in ('Join', 'Aggregate'))
        events = read(report / 'spark/event-summary.json')
        assert events['status'] == 'passed' and events['stages']
        assert all(s['Failure Reason'] is None for s in events['stages'])
        resource = read(report / 'spark-process/monitor.json')
        memory = read(report / 'spark/linux-memory.json')
        assert resource['status'] == memory['status'] == 'passed'
        assert resource['breach'] is memory['breach'] is None
        assert min(resource['gate_ram_gib']) >= 4 and resource['gate_disk_gib'] >= 8
        assert resource['min_available_gib'] >= 1.25 and resource['elapsed_seconds'] <= 600
        assert resource['max_output_temp_bytes_observed'] <= 2 * GIB
        assert 0 < memory['peak_tree_rss_bytes'] <= memory['rss_limit_bytes'] == 2 * GIB
        assert memory['peak_jvm_rss_bytes'] > 0 and memory['peak_python_rss_bytes'] > 0
        assert memory['cgroup_version'] in (1, 2)
        assert 0 < memory['cgroup_peak_bytes'] <= memory['cgroup_limit_bytes'] == 2 * GIB
        command = resource['command']
        for flag, expected in (('--memory', '2g'), ('--memory-swap', '2g'), ('--cpus', '2'), ('--network', 'none')):
            assert command[command.index(flag) + 1] == expected
        assert any('target=/inputs,readonly' in x for x in command)
        projection_bytes = sum(c['bytes'] for chunks in converted['chunks'].values() for c in chunks)
        projection_rows = sum(c['rows'] for chunks in converted['chunks'].values() for c in chunks)
        summaries[role] = {'run_id': run_id, 'users': parity['users'], 'items': parity['items'],
                           'interactions': parity['interactions'], 'quality': value['quality'],
                           'eligibility_before_split': value['eligibility'],
                           'zero_positive_users': value['history_histogram']['0'],
                           'history_histogram': value['history_histogram'],
                           'stages': len(events['stages']), 'reference_seconds': read(report / 'reference-timing.json')['elapsed_seconds'],
                           'jvm_startup_seconds': etl['jvm_startup_seconds'], 'etl_wall_seconds': etl['etl_wall_seconds'],
                           'write_and_readback_seconds': etl['write_and_readback_seconds'],
                           'compact_audit_seconds': etl['compact_audit_seconds'],
                           'process_wall_seconds': resource['elapsed_seconds'],
                           'peak_tree_rss_bytes': memory['peak_tree_rss_bytes'],
                           'peak_python_rss_bytes': memory['peak_python_rss_bytes'],
                           'peak_jvm_rss_bytes': memory['peak_jvm_rss_bytes'],
                           'cgroup_version': memory['cgroup_version'], 'cgroup_peak_bytes': memory['cgroup_peak_bytes'],
                           'host_min_available_gib': resource['min_available_gib'],
                           'parquet_output_bytes': manifest['output_bytes'],
                           'parquet_parts': sum(t['parquet_files'] for t in etl['tables'].values()),
                           'projection_bytes': projection_bytes, 'projection_rows': projection_rows,
                           'projected_input_rows_per_etl_second': projection_rows / etl['etl_wall_seconds'],
                           'task_io': events['logical_task_io']}
        include(report)
        include(output)
    assert canonical['L'] == canonical['restart']
    assert (len(canonical['L']['users']), len(canonical['L']['games']), len(canonical['L']['interactions'])) == (25485, 2869, 47492)
    for stage in inputs['plans']:
        assert read(evidence / f'conversion-{stage}-process/monitor.json')['status'] == 'passed'
    reuse = read(evidence / 'conversion-L-reuse.json')
    assert reuse['status'] == 'verified-reuse' and reuse['new_chunks'] == 0
    # Keep acceptance evidence immutable; living source/docs carry provenance only.
    for path in sorted(evidence.rglob('*')):
        if path.is_file() and path not in (evidence / 'verification.json', evidence / 'acceptance-manifest.json'):
            include(path)
    include(ROOT / inputs['previous_acceptance'] / 'acceptance-manifest.json')
    include(ROOT / inputs['previous_acceptance'] / 'verification.json')
    manifest_path = evidence / 'acceptance-manifest.json'
    if manifest_path.exists():
        assert read(manifest_path)['evidence'] == files, 'Frozen scale evidence changed'
        assert not record, 'Already accepted; omit --record for read-only verification'
    elif record:
        save(manifest_path, {'evidence': files, 'source_and_doc_provenance': {
            p: sha(ROOT / p) for p in inputs['provenance_files']},
            'policy': 'Evidence immutable; living docs/source may advance after accepted provenance.'})
    else:
        raise ValueError('Missing acceptance manifest; use --record only after all checks')
    result = {'schema_version': 'f1-scale-acceptance.1', 'status': 'passed', 'checked_at_utc': now(),
              'scope': 'F1 local M20k/L25485 ETL, exact parity, L restart, real cgroup/RSS and regression',
              'tests': test_count, 'protected_historical_files': previous['protected_historical_files'],
              'frozen_previous_evidence_files': previous['frozen_evidence_files'],
              'frozen_scale_evidence_files': len(files), 'runs': summaries,
              'serving_activation': False, 'next_stage': 'F2 context/card/train-only catalog/splits/candidates freeze',
              'limits': ['L is the complete existing V1 source, 59,305 raw reviews; no million-row or multi-node claim.',
                         'S/M uniform samples need not be nested; no paired model comparison or quality metrics.',
                         'RSS sampled at 0.5s may miss spikes/shared pages; cgroup peak includes page cache.',
                         'Reference Windows/Spark Linux have different output costs; no controlled speedup/cache claim.',
                         'F2-F7, model reruns, browser QA and independent-machine acceptance remain unmeasured.']}
    if record:
        assert not (evidence / 'verification.json').exists()
        save(evidence / 'verification.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, required=True)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    result = verify(ROOT / args.run_dir, args.record)
    print(json.dumps({k: result[k] for k in ('status', 'tests', 'protected_historical_files',
                                          'frozen_previous_evidence_files', 'frozen_scale_evidence_files', 'next_stage')}, indent=2))
