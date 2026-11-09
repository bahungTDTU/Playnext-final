"""Read-only acceptance of F1 pilot evidence, output hashes, parity and preserved history."""
import argparse
import json
from pathlib import Path
from scripts.f1_common import ROOT, sha, signature, save, GIB, verify_conversion, now
from scripts.run_f1 import compare


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def verify(evidence, write=False):
    evidence = Path(evidence)
    inputs = read(evidence / 'acceptance-inputs.json')
    old = read(ROOT / 'output/final/f0/20261004T123500Z/protected-before.json')
    assert all(sha(ROOT / k) == v for k, v in old.items()), 'Protected historical file changed'
    f0 = read(ROOT / 'output/final/f0/20261004T123500Z/evidence-manifest.json')['files']
    fixed_f0 = {k: v for k, v in f0.items() if k.startswith('output/final/f0/') or k == 'configs/final/f1-pilot.json'}
    f0_sample = ROOT / 'data/processed/final/f0/20261004T123500Z'
    for name, expected in read(ROOT / 'output/final/f0/20261004T123500Z/v1-survey/manifest.json')['outputs'].items():
        fixed_f0[(f0_sample / name).relative_to(ROOT).as_posix()] = expected
    fixed_f0['data/raw/final-f0/20261004T123500Z/steam_reviews.gz.prefix'] = read(
        ROOT / 'output/final/f0/20261004T123500Z/data-audit.json')['v2_prefix']['sha256']
    assert all(sha(ROOT / k) == v for k, v in fixed_f0.items()), 'Frozen F0 evidence/plan changed'
    conversion = ROOT / inputs['conversion']
    c = verify_conversion(conversion)
    plan = read(ROOT / 'configs/final/f1-pilot.json')
    assert c['status'] == 'completed' and c['plan_sha256'] == signature(plan)
    assert c['inputs']['reviews']['sha256'] == plan['source']['sha256']['reviews']
    assert c['inputs']['metadata']['sha256'] == plan['source']['sha256']['metadata']
    assert any(e['status'] == 'interrupted' for e in c['events']), 'No conversion interruption evidence'
    assert any(e.get('reused_chunks', 0) >= 2 and e['status'] == 'completed' for e in c['events']), 'No verified conversion resume'
    environment = read(evidence / 'environment.json')
    assert environment['pip_check_exit_code'] == 0
    assert all(pin in environment['pip_freeze'] for pin in ('pyspark==4.0.4', 'py4j==0.10.9.9'))
    dep = read(evidence / 'dependency-plan.json')
    downloads = evidence / 'dependencies-ranges'
    assert read(downloads / 'ranges.json')['status'] == 'passed'
    assert dep['download_bytes'] + environment['python_base_layers_bytes'] < dep['ceiling_bytes']
    for package in dep['packages'].values():
        f = downloads / package['file']['filename']
        assert sha(f) == package['file']['digests']['sha256']
    assert read(evidence / 'f0-sample-parity.json')['status'] == 'passed'
    runtime = read(evidence / 'runtime-final.json')
    assert runtime['status'] == 'passed' and all(c['exit_code'] == 0 for c in runtime['commands'])
    tests = next(c for c in runtime['commands'] if 'pytest' in c['args'])['stdout']
    assert '51 passed' in tests
    before = read(evidence / 'runtime-before.json')
    after = read(evidence / 'runtime-after.json')
    assert before['status'] == after['status'] == 'passed'
    assert before['database'] == after['database'] and before['models_loaded'] == after['models_loaded']
    run_summaries = {}
    fixed_files = {ROOT / k: v for k, v in fixed_f0.items()}
    fixed_files.update({ROOT / k: v for k, v in old.items()})
    for role, run_id in inputs['runs'].items():
        base = ROOT / 'experiments/final' / run_id
        m = read(base / 'manifest.json')
        assert m['status'] == 'completed' and not m['serving_activation']
        assert m['runtime_override']['image_id'] == environment['image_id']
        output = ROOT / m['output']
        assert output.exists() and not output.with_name(output.name + '.incomplete').exists()
        for name, expected in m['outputs'].items():
            path = output / name
            assert sha(path) == expected, 'Parquet/output hash mismatch'
            if path.suffix == '.parquet':
                with path.open('rb') as handle:
                    assert handle.read(4) == b'PAR1'
                    handle.seek(-4, 2)
                    assert handle.read(4) == b'PAR1'
            fixed_files[path] = expected
        parity = compare(base / 'reference.json', base / 'spark/canonical.json')
        assert parity['status'] == read(base / 'parity.json')['status'] == 'passed'
        etl = read(base / 'spark/etl.json')
        assert etl['spark'] == '4.0.4' and etl['conf']['spark.master'] == 'local[2]'
        assert etl['java'] == '17.0.15' and etl['python'] == '3.11.17'
        assert etl['tables']['interactions']['rows'] == parity['interactions']
        assert etl['tables']['users']['rows'] == parity['users']
        schemas = {f['name']: f['type'] for f in etl['tables']['interactions']['schema']['fields']}
        assert schemas['positive'] == 'boolean' and schemas['posted_date'] == 'date'
        plans = read(base / 'spark/plans.json')
        assert all(token in plans['interactions'] for token in ('Join', 'Aggregate'))
        assert 'Window' in plans['games']
        events = read(base / 'spark/event-summary.json')
        assert events['status'] == 'passed' and len(events['stages']) >= 1
        assert all(s['Failure Reason'] is None for s in events['stages'])
        resource = read(base / 'spark-process/monitor.json')
        memory = read(base / 'spark/linux-memory.json')
        assert resource['status'] == 'passed' and resource['breach'] is None
        assert min(resource['gate_ram_gib']) >= 4 and resource['min_available_gib'] >= 1.25
        assert resource['elapsed_seconds'] <= 600 and memory['peak_tree_rss_bytes'] <= 2 * GIB
        assert memory['peak_jvm_rss_bytes'] > 0 and memory['peak_python_rss_bytes'] > 0
        assert '--memory' in resource['command'] and '--cpus' in resource['command']
        run_summaries[role] = {'run_id': run_id, 'users': parity['users'], 'items': parity['items'],
                               'interactions': parity['interactions'], 'stages': len(events['stages']),
                               'jvm_startup_seconds': etl['jvm_startup_seconds'],
                               'etl_wall_seconds': etl['etl_wall_seconds'],
                               'compact_audit_seconds': etl['compact_audit_seconds'],
                               'process_wall_seconds': resource['elapsed_seconds'],
                               'peak_tree_rss_bytes': memory['peak_tree_rss_bytes'],
                               'peak_python_rss_bytes': memory['peak_python_rss_bytes'],
                               'peak_jvm_rss_bytes': memory['peak_jvm_rss_bytes'],
                               'cgroup_peak_bytes': memory['cgroup_peak_bytes'] or None,
                               'host_min_available_gib': resource['min_available_gib'],
                               'parquet_output_bytes': m['output_bytes'],
                               'task_io': events['logical_task_io']}
        for path in list(base.rglob('*')) + [output / 'manifest.json']:
            if path.is_file():
                fixed_files[path] = sha(path)
    canonical = read(ROOT / 'experiments/final' / inputs['runs']['S'] / 'spark/canonical.json')
    restart = read(ROOT / 'experiments/final' / inputs['runs']['restart'] / 'spark/canonical.json')
    assert canonical == restart
    assert canonical['eligibility'] == {'1': 1959, '3': 700, '5': 263}
    assert canonical['history_histogram']['0'] == 499
    assert (len(canonical['users']), len(canonical['games']), len(canonical['interactions'])) == (5000, 1390, 9296)
    assert canonical['users'] == sorted(read(f0_sample / 'users.json'))
    assert canonical['games'] == read(f0_sample / 'games.json')
    f0_pairs = [json.loads(line) for line in (f0_sample / 'interactions.jsonl').read_text(encoding='utf-8').splitlines()]
    assert canonical['interactions'] == sorted(f0_pairs, key=lambda r: (r['user_id'], r['source_id']))
    fixture = read(ROOT / 'experiments/final' / inputs['runs']['fixture'] / 'spark/canonical.json')
    assert fixture['quality']['conflicting_pairs_removed'] == 1 and fixture['quality']['invalid_label'] == 1
    assert fixture['history_histogram']['0'] == 1
    failed = {rid: read(ROOT / 'experiments/final' / rid / 'manifest.json')['status'] for rid in inputs['failed_runs']}
    assert all(v == 'failed' for v in failed.values())
    assert all(not (ROOT / 'data/processed/final/f1' / rid).exists() for rid in failed)
    for path in conversion.rglob('*'):
        if path.is_file():
            fixed_files[path] = sha(path)
    # Evidence freezes, living docs/source get provenance hashes but may advance in F2.
    for name in ('acceptance-inputs.json', 'environment.json', 'runtime-final.json', 'runtime-before.json',
                 'runtime-after.json', 'f0-sample-parity.json', 'dependency-plan.json'):
        path = evidence / name
        fixed_files[path] = sha(path)
    frozen = {str(path.relative_to(ROOT)).replace('\\', '/'): digest for path, digest in fixed_files.items()}
    manifest_path = evidence / 'acceptance-manifest.json'
    if manifest_path.exists():
        recorded = read(manifest_path)
        assert frozen == recorded['evidence'], 'Frozen F1 evidence changed'
    elif write:
        sources = [ROOT / p for p in inputs['provenance_files']]
        save(manifest_path, {'evidence': frozen, 'source_and_doc_provenance': {str(p.relative_to(ROOT)): sha(p) for p in sources},
                             'policy': 'Evidence immutable; living docs/source may advance. Source hashes record accepted provenance, not a permanent working-tree lock.'})
    else:
        raise ValueError('Acceptance manifest missing; use --record once after checks')
    result = {'schema_version': 'f1-acceptance.1', 'status': 'passed', 'checked_at_utc': now(),
              'scope': 'F1 real Spark S5k pilot, fixtures, Parquet/plan/events/parity/resources/resume/restart; M/L not run',
              'tests': 51, 'protected_historical_files': len(old), 'frozen_f0_evidence_files': len(fixed_f0),
              'frozen_evidence_files': len(frozen), 'runs': run_summaries, 'failed_runs_preserved': failed,
              'next_gates': {'M20k_L25485': 'NOT RUN: separate run/config and fresh gate required',
                             'F2_context_freeze': 'NOT RUN', 'F3_model_reruns': 'NOT RUN',
                             'serving_activation': False, 'V2_positive_policy': 'blocked: no recommend in F0 prefix'},
              'limits': ['Only S5k local ETL, smaller than historical M1 sample20k; no large-data/cluster scalability claim.',
                         'Cgroup peak was unavailable in this container mount; null is not zero. Python+JVM RSS measured.',
                         'Timing includes different output/audit costs and Windows-reference/Linux-Spark runtimes; no controlled speedup claim.',
                         'No F2 splits/catalog/protocol, model training/comparison, new browser QA or independent-machine acceptance.']}
    if write:
        if (evidence / 'verification.json').exists():
            raise ValueError('Acceptance already recorded; omit --record for read-only verification')
        save(evidence / 'verification.json', result)
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir', type=Path, required=True)
    p.add_argument('--record', action='store_true')
    a = p.parse_args()
    result = verify(ROOT / a.run_dir, a.record)
    print(json.dumps({'status': result['status'], 'tests': result['tests'],
                      'protected': result['protected_historical_files'], 'scope': result['scope']}, indent=2))
