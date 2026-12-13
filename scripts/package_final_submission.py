"""Build the final submission from tracked application sources and pinned serving artifacts."""
import ast
import gzip
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from scripts.package_project import ROOT, digest, verify_archive

REPORT = Path('output/reports/final-20261128')
M1 = '20260915T050327853533Z-seed42'


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def verified(files, base, hashes):
    for relative, expected in hashes.items():
        path = (base / relative.replace('\\', '/')).resolve()
        name = path.relative_to(ROOT).as_posix()
        if digest(path.read_bytes()) != expected:
            raise ValueError(f'Pin mismatch for {name}')
        files.add(name)


def build(destination):
    paths = ['backend', 'configs', 'frontend', 'ml', 'scripts', 'tests', 'docker',
             '.env.example', '.gitignore', '.python-version', 'docker-compose.yml', 'pytest.ini',
             'requirements*.lock', 'requirements*.in', 'SUBMISSION.md', 'README.md',
             'docs/product', 'docs/operations/discovery.md', 'docs/testing/catalog-refresh-20261213.md',
             'docs/testing/catalog-refresh', 'docs/testing/sports-diversity', 'docs/testing/outside-refinement',
             REPORT.as_posix()]
    listing = subprocess.check_output(['git', 'ls-files', '-z', '--', *paths], cwd=ROOT)
    files = {p.decode() for p in listing.split(b'\0') if p}
    for pattern in ('index.html', 'favicon.svg', 'playnext-feature.svg', 'assets/*.css', 'assets/*.js'):
        files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'frontend/dist').glob(pattern))
    if not (ROOT/'frontend/dist/index.html').is_file():
        raise FileNotFoundError('Build the frontend before packaging')
    data = read('configs/m1-data.json')
    files.add(data['processed'] + '/games.json')
    overrides = {}
    for kind in ('m1', 'm4', 'semantic', 'course'):
        pointer_path = f'configs/{kind}-serving.json'
        pointer = {} if kind == 'm1' else read(pointer_path)
        if pointer:
            files.add(pointer_path)
        run = M1 if kind == 'm1' else pointer['run_id']
        folder = Path('experiments') / kind / run
        manifest = read(folder/'manifest.json')
        files.add((folder/'manifest.json').as_posix())
        if kind != 'm1':
            files.add((folder/'verification.json').as_posix())
        reports = manifest['report_hashes']
        artifacts = manifest['artifact_hashes']
        if kind == 'course':
            reports = {'summary.json': reports['summary.json']}
            artifacts = {'seed42/rules.json': artifacts['seed42/rules.json']}
            overrides[pointer_path] = json.dumps({**pointer, 'scope':'serving'}).encode()
        elif kind == 'semantic':
            artifacts = {n:artifacts[n] for n in ('embeddings.npy', 'catalog.json')}
        else:
            artifacts = {n:v for n,v in artifacts.items() if n.replace('\\','/').startswith('model/')}
        verified(files, ROOT/folder, reports)
        verified(files, ROOT/manifest['artifact_path'], artifacts)
    pointer = read('configs/f4-serving.json')
    bundle = Path(pointer['bundle'])
    files.add('configs/f4-serving.json')
    verified(files, ROOT/bundle, {'manifest.json':pointer['manifest_sha256']})
    manifest = read(bundle/'manifest.json')
    verified(files, ROOT/bundle, manifest['files'])
    files.add(manifest['source_run']+'/seed42/evaluation/metrics.json')
    # Ship only the ID/date projection of the pinned metadata, never the raw archive.
    archive = ROOT/data['metadata']
    source_hash = data['expected_sha256']['metadata']
    if digest(archive.read_bytes()) != source_hash:
        raise ValueError('Steam metadata source mismatch')
    pairs = set()
    with gzip.open(archive, 'rt', encoding='utf8') as source:
        for line in source:
            row = ast.literal_eval(line)
            appid, day = str(row.get('id','')), row.get('release_date')
            if appid.isdecimal() and isinstance(day,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',day):
                pairs.add((appid,day))
    projected = ''.join(json.dumps({'id':i,'release_date':d})+'\n' for i,d in sorted(pairs)).encode()
    payload = gzip.compress(projected, mtime=0)
    overrides['submission-data/dates.json.gz'] = payload
    overrides['submission-data/dates-source.json'] = json.dumps({
        'sha256':digest(payload),'source_sha256':source_hash,
        'observed_at':read('docs/testing/catalog-refresh/portal-before.json')['store']['observed_at']}).encode()
    destination.parent.mkdir(parents=True, exist_ok=True)
    hashes = {}
    with zipfile.ZipFile(destination, 'x', zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files | overrides.keys()):
            path = Path(name)
            if path.is_absolute() or '..' in path.parts or name.endswith(('predictions.jsonl','splits.json','cases.json')) or name.startswith(('data/raw/','.env.')) and name != '.env.example' or path.name == '.env':
                raise ValueError('Disallowed submission path: '+name)
            content = overrides[name] if name in overrides else (ROOT/path).read_bytes()
            hashes[name] = digest(content)
            z.writestr(name, content)
        z.writestr('HANDOFF_MANIFEST.json', json.dumps({'files':hashes,'scope':'Final report, application and serving data'},indent=2))
    count = verify_archive(destination)
    checksum = digest(destination.read_bytes())
    destination.with_suffix('.sha256').write_text(f'{checksum}  {destination.name}\n', encoding='ascii')
    print(destination.name, count, checksum)


if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve())
