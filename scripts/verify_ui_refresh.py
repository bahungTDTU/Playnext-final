"""Verify saved local UI acceptance; never launch a model or rewrite old evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
UI_FILES = ['frontend/src/'+name for name in
            ('App.tsx','ui.tsx','style.css','accessibility.css','atmosphere.css',
             'GameAtmosphere.tsx','GameArtwork.tsx','i18n.tsx','en.json')]
UI_FILES += ['frontend/index.html','frontend/public/favicon.svg',
             'frontend/package.json','frontend/package-lock.json','design-system/playnext/MASTER.md',
             'scripts/verify_ui_refresh.py','docs/testing/ui-refresh-20261012.md']


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def historical_evidence():
    paths = [ROOT/'output/final/f0/20261004T123500Z/protected-before.json',
             ROOT/'output/final/f1/20261004T133500Z/acceptance-manifest.json',
             ROOT/'output/final/f1-scale/20261004T145500Z/acceptance-manifest.json']
    merged = {}
    for path in paths:
        value=read(path)
        for name,digest in value.get('evidence',value).items():
            target=(ROOT/name).resolve()
            assert target.is_relative_to(ROOT), 'Historical path outside project'
            assert sha(target)==digest, 'Historical evidence changed: '+name
            merged[name]=digest
    return len(merged)


def verify(folder, record=False):
    assert folder.is_relative_to(ROOT/'output/final'), 'Use an evidence directory under output/final'
    marker=folder/'acceptance-manifest.json'
    historical_count=historical_evidence()
    if not record:
        accepted=read(marker)
        for name,digest in accepted['evidence'].items():
            assert sha(folder/name)==digest, 'UI evidence changed: '+name
        current_matches=all(sha(ROOT/name)==digest for name,digest in accepted['ui_source_provenance'].items())
        return {'status':'passed','scope':'saved local UI acceptance',
                'browser_checks_passed':read(folder/'verification.json')['browser_checks_passed'],
                'current_ui_matches_accepted':current_matches,'historical_files_checked':historical_count,
                'note':'If current UI differs, this verifies only the saved acceptance; run new QA for changed source.'}
    if marker.exists() or (folder/'verification.json').exists():
        raise ValueError('Acceptance already recorded; omit --record for read-only verification')
    browser=read(folder/'browser-checks.json')
    assert browser['failed']==0 and not any(row.get('pass') is False for row in browser['checks'])
    passes={row['check'] for row in browser['checks'] if row.get('pass') is True}
    required={'real registration and reload session','reload retains EN locale',
              'locale switch retains 3 unsaved favorites','browser Back protects unsaved draft',
              'wishlist survives reload','3-support recommendations after real save',
              'zero-history recommendations served','1-support profile save','5-support profile save',
              'Escape restores original card focus after similar navigation',
              'removed recommendation retains focus in next card',
              'research summary uses real registry','login retry succeeds and preserves email on locale change'}
    for page in ('discover','recommendations','preferences','wishlist','research','login'):
        required.update(f'{page} layout {width}' for width in (375,768,1024,1440))
    required.update(f'register final layout {width}' for width in (375,768,1024,1440))
    assert required<=passes, 'Missing required observed UI checks'
    runtime=read(folder/'runtime.json')
    assert runtime['status']=='passed' and all(c['exit_code']==0 for c in runtime['commands'])
    test_stdout=next(c['stdout'] for c in runtime['commands'] if 'pytest' in c['args'])
    tests=int(re.search(r'(\d+) passed',test_stdout)[1])
    assert read(folder/'i18n.json')['status']=='passed'
    assert read(folder/'contrast.json')['status']=='passed'
    assert read(folder/'database-preservation.json')['public_unchanged']
    assert read(folder/'database-preservation.json')['qa_schema_removed']
    assert read(folder/'runtime-live.json')['status']=='passed'
    build=(folder/'build-final.log').read_text(encoding='utf-8-sig')
    assert 'built in' in build and 'Build failed' not in build
    assert (ROOT/'docs/testing/ui-refresh-20261012.md').exists()
    provenance={name:sha(ROOT/name) for name in UI_FILES}
    for name in UI_FILES:
        target=folder/'source-final'/name
        assert not target.exists(), 'Do not overwrite archived source'
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,target)
    result={'status':'passed','scope':'local UI refresh; real browser and runtime regression',
            'checked_at_utc':datetime.now(timezone.utc).isoformat(),'tests':tests,
            'browser_checks_passed':len(passes),'historical_files_checked':historical_count,
            'i18n_static_calls':read(folder/'i18n.json')['staticTranslationCalls'],
            'public_database_unchanged':True,'F2_context_build':'NOT RUN',
            'limits':browser['notRun'],'inconclusive':browser['inconclusive']}
    (folder/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    evidence={str(p.relative_to(folder)).replace('\\','/'):sha(p) for p in folder.rglob('*')
              if p.is_file() and p.name!='acceptance-manifest.json' and '__pycache__' not in p.parts}
    marker.write_text(json.dumps({'evidence':evidence,'ui_source_provenance':provenance,
                      'policy':'UI evidence immutable; living source may advance with a new QA run.'},indent=2)+'\n',encoding='utf-8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    print(json.dumps(verify((ROOT/args.run_dir).resolve(),args.record),ensure_ascii=False,indent=2))
