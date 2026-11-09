"""Allowlisted midterm source/reports ZIP; excludes local data, credentials and runtimes."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'submissions/midterm-20260930'
EXT={'.py','.ps1','.md','.json','.lock','.in','.toml','.ini','.yaml','.yml','.ts','.tsx','.css','.html','.svg','.png','.csv','.cjs'}
def sha(data):return hashlib.sha256(data).hexdigest()
def files():
    project=BASE/'project'
    for p in project.rglob('*'):
        if not p.is_file() or p.is_symlink():continue
        rel=p.relative_to(project);parts=rel.parts
        if any(n in parts for n in ['node_modules','dist','__pycache__','.pytest_cache','.venv','data','artifacts','releases','.playwright-cli']):continue
        if p.name.startswith('.env') and p.name!='.env.example':continue
        if p.name in ['m4-serving.json','semantic-serving.json']:continue
        if parts[0]=='output':
            if len(parts)>1 and parts[1]=='playwright' and p.suffix=='.png':yield p
            elif len(parts)>1 and parts[1]=='reports':
                if any(n.endswith('-pages') for n in parts):continue
                if p.suffix in EXT|{'.pdf','.docx','.tex','.cls','.zip'}:yield p
        elif p.suffix in EXT or p.name in ['.env.example','.gitignore','.python-version']:yield p
    for name in ['README_SUBMISSION.md','provenance.json','verification.json']:
        yield BASE/name
def verify(path):
    with zipfile.ZipFile(path) as z:
        names=z.namelist();assert len(names)==len(set(names)) and z.testzip() is None
        m=json.loads(z.read('SUBMISSION_MANIFEST.json'));assert set(names)==set(m['files'])|{'SUBMISSION_MANIFEST.json'}
        for n,h in m['files'].items():
            p=PurePosixPath(n);assert not p.is_absolute() and '..' not in p.parts and ':' not in n and '\\' not in n
            assert '.env' not in p.parts and not {'data','artifacts','node_modules'}.intersection(p.parts)
            assert sha(z.read(n))==h
        assert 'project/ml/advanced.py' not in names and 'project/ml/semantic.py' not in names
        return len(m['files'])
def build(target=None):
    target=target or ROOT/'releases/Playnext_Midterm_Group6_20260930.zip'
    chosen=list(files());payload={str(p.relative_to(BASE)).replace('\\','/'):p.read_bytes() for p in chosen}
    manifest={'scope':'M0-M3 source, measured evidence and revised English reports; regenerate data/models; no credentials/database/runtime','files':{n:sha(v) for n,v in payload.items()}}
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED) as z:
        for n,v in payload.items():z.writestr(n,v)
        z.writestr('SUBMISSION_MANIFEST.json',json.dumps(manifest,indent=2))
    count=verify(target)
    target.with_suffix('.sha256').write_text(sha(target.read_bytes())+'  '+target.name+'\n')
    print(f'PASS: {count} verified files; {target}; {target.stat().st_size} bytes')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--verify',type=Path)
    parser.add_argument('--base',type=Path);parser.add_argument('--output',type=Path);args=parser.parse_args()
    if args.base:BASE=args.base.resolve()
    if args.verify:print(f'PASS: {verify(args.verify)} verified files')
    else:build(args.output)
