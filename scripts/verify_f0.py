"""Check F0 evidence and protected history; no training or historical writes.

First use creates verification and an evidence hash manifest. Subsequent uses
verify the saved manifest without rewriting it. Finalize docs before first use.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

from scripts.survey_data import ROOT, digest, write_json

ASPECTS = ['Dữ liệu','EDA','Thuật toán','Nghiên cứu','Onboarding','Giao diện',
           'Cá nhân hóa','Giải thích','Backend','Database','Bảo mật','Kiểm thử',
           'Hiệu năng','Vận hành','Quan sát','Tài liệu']


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def check(folder):
    folder = folder.resolve()
    assert folder.is_relative_to(ROOT), 'Evidence must be inside this project'
    old = read(folder/'protected-before.json')
    changed = [name for name, sha in old.items() if not (ROOT/name).is_file() or digest(ROOT/name)!=sha]
    assert not changed, 'Protected historical files changed: '+str(changed)
    runtime = read(folder/'runtime-after-patch.json')
    assert runtime['status']=='passed' and len(runtime['commands'])==5
    assert all(row['exit_code']==0 for row in runtime['commands'])
    pytest = next(row for row in runtime['commands'] if 'pytest' in row['args'])
    test_count = int(re.search(r'(\d+) passed', pytest['stdout'])[1])
    assert test_count >= 46
    assert '6.4.3' in next(row for row in runtime['commands'] if row['cwd']=='frontend')['stdout']
    audit = read(folder/'m1-audit.json')
    assert audit['status']=='passed' and audit['prediction_rows_checked']==9414 and audit['summary_rows_checked']==36
    for family in ('m4','semantic'):
        runs = read(ROOT/f'experiments/{family}/latest.json')['runs']
        assert len(runs)==3
        for run in runs:
            assert read(ROOT/f'experiments/{family}'/run/'verification.json')['status']=='passed'
    assert read(folder/'npm-audit-after.json')['metadata']['vulnerabilities']['total']==0
    assert read(ROOT/'frontend/package.json')['devDependencies']['vite']=='6.4.3'
    i18n = read(folder/'i18n.json')
    assert i18n['status']=='passed' and i18n['staticTranslationCalls']==197
    assert read(folder/'semantic-pip.json')['exit_code']==0
    semantic = read(folder/'semantic-smoke.json')
    assert semantic['status']=='passed' and semantic['encoder_hashes_verified'] and semantic['shape']==[2,384]
    live = read(folder/'runtime-probe-after.json')
    assert live['status']=='passed' and all(row['loaded'] for row in live['models_loaded'].values())
    assert all(row['cwd_matches_project_root'] and row['launched_from_project_venv'] and row['serves_expected_module'] for row in live['server_source'])
    assert live['http']['/']['matches_current_dist']
    resources = read(folder/'resources-after.json')
    assert resources['api_health']['body']['model_loaded']
    assert 'game-recommender-db-1' in resources['docker_containers']['output']
    data = read(folder/'data-audit.json')
    assert data['status']=='passed' and data['v1_counts']['unique_source_users']==25485
    assert data['v1_counts']['joined_positive_interactions']==47492
    assert data['v1_counts']['sample']['interactions']==9296
    manifest = read(folder/'v1-survey/manifest.json')
    for key, values in manifest['inputs'].items():
        assert digest(ROOT/manifest['config'][key])==values['sha256']
    for name, sha in manifest['outputs'].items():
        assert digest(ROOT/manifest['config']['processed']/name)==sha
    prefix = data['v2_prefix']
    assert prefix['compressed_bytes_read']==1048576 and prefix['schema']['records']==4703
    assert prefix['recommend_type_counts']=={'NoneType':4703}
    assert not prefix['eligible_for_v1_positive_policy'] and not prefix['full_histories_verified']
    assert 'Content-Range: bytes 0-1048575/1338063248' in (folder/'v2-prefix-headers.txt').read_text()
    browser = read(folder/'browser-smoke.json')
    assert browser['status']=='passed'
    names = {row['check'] for row in browser['checks']}
    assert {'zero-history','save-support-1','save-support-3','save-support-5',
            'select-bpr','select-hybrid_fixed','select-hybrid_adaptive','select-hybrid_mmr',
            'select-semantic','select-semantic_hybrid','VI-EN-draft-and-discard',
            'wishlist-hidden-profile-locale-reload','desktop1440-mobile390'} <= names
    assert read(folder/'browser-keyboard.json')['escapeFocusRestored']
    matrix = (ROOT/'docs/final/upgrade-matrix.md').read_text(encoding='utf-8')
    matrix_rows = [line.split('|')[1].strip() for line in matrix.splitlines() if line.startswith('|')]
    assert [name for name in matrix_rows if name in ASPECTS]==ASPECTS
    pilot = read(ROOT/'configs/final/f1-pilot.json')
    assert pilot['source']['sampling_seed']==104 and pilot['source']['sizes_users']=={'S':5000,'M':20000,'L':25485}
    assert not pilot['namespace']['serving_activation'] and pilot['runtime_candidate']['master']=='local[2]'
    ram_pass = resources['ram_available_min_gib']>=pilot['budgets']['ram_available_min_gib_before_launch']
    evidence = [path for path in folder.rglob('*') if path.is_file() and path.name not in
                ('verification.json','evidence-manifest.json','protected-after.json')]
    additional = ['STATUS.md','README.md','BAN_GIAO.md','DECISIONS.md','docs/backlog.md',
                  'docs/testing/acceptance.md','docs/testing/f0-report.md','docs/final/upgrade-matrix.md',
                  'configs/final/f1-pilot.json','scripts/check_m2.py','scripts/verify_m1.py',
                  'scripts/resource_preflight.py','scripts/audit_final_data.py','scripts/probe_final_runtime.py',
                  'scripts/verify_f0.py','tests/test_f0.py','frontend/package.json','frontend/package-lock.json',
                  'output/playwright/f0-final-desktop.png','output/playwright/f0-final-mobile.png',
                  'output/playwright/f0-final-mobile-viewport.png']
    evidence += [ROOT/name for name in additional]
    hashes = {p.relative_to(ROOT).as_posix():digest(p) for p in sorted(set(evidence))}
    existing = folder/'verification.json'
    if existing.exists():
        saved = read(folder/'evidence-manifest.json')['files']
        assert hashes==saved, 'F0 evidence changed after acceptance; preserve and use a new run for new work'
        result = read(existing)
    else:
        write_json(folder/'protected-after.json', {'status':'passed','files_checked':len(old),'changed':changed})
        write_json(folder/'evidence-manifest.json', {'files':hashes})
        result = {'status':'passed','stage':'F0','checked_at_utc':datetime.now(timezone.utc).isoformat(),
                  'tests_passed':test_count,'protected_files_unchanged':len(old),'matrix_rows':len(ASPECTS),
                  'evidence_files':len(hashes),'runtime_model_families':list(live['models_loaded']),
                  'checks':['runtime/pip/Alembic/tests/build/M1 audit','i18n/semantic lock/encoder smoke',
                            'HTTP PID/source/static/registered models','live DB/web resource snapshot',
                            'full V1 hashes/quality/complete-user sample and actual V2 prefix',
                            '16-aspect source/evidence gap matrix','frozen conditional F1 scope/budgets',
                            'real browser/keyboard/mobile and protected historical hashes'],
                  'next_stage_gates':{'F1_spark_ram': 'PASS' if ram_pass else 'FAIL',
                      'ram_available_min_gib':resources['ram_available_min_gib'],
                      'required_available_gib':pilot['budgets']['ram_available_min_gib_before_launch'],
                      'V2_positive_policy':'FAIL','Spark_implementation':'NOT RUN'},
                  'limits':['F0 only; not M5/M6 acceptance or production readiness.',
                            'Historical M4/semantic audits checked for status/hashes; not retrained or replayed in F0.',
                            'No API load/WCAG certification/independent-machine/Spark performance claim.']}
        write_json(existing,result)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    args = parser.parse_args()
    try:
        check(args.run_dir)
    except Exception as exc:
        print('FAIL: '+str(exc),file=sys.stderr)
        raise SystemExit(1)
