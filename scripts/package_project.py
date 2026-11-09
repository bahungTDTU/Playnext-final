"""Create and verify a source handoff ZIP using Python standard library only."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = ('backend', 'frontend', 'ml', 'scripts', 'tests', 'configs', 'docs', 'experiments')
EXCLUDED = {'node_modules', 'dist', '__pycache__', '.pytest_cache'}
EXTENSIONS = {'.py', '.ps1', '.md', '.json', '.lock', '.in', '.toml', '.ini', '.yaml', '.yml', '.ts', '.tsx', '.css', '.html', '.svg', '.png', '.csv', '.txt', '.cjs'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def selected_files(root):
    files = [p for p in root.iterdir() if p.is_file() and (p.suffix in EXTENSIONS or p.name in {'.env.example', '.gitignore', '.python-version'})]
    for directory in DIRECTORIES:
        files.extend(p for p in (root/directory).rglob('*') if p.is_file() and p.suffix in EXTENSIONS
                     and not EXCLUDED.intersection(p.relative_to(root).parts) and not p.is_symlink())
    files.extend((root/'output/playwright').glob('*.png'))
    return sorted(p for p in files if not p.is_symlink() and p.name not in ('m4-serving.json','semantic-serving.json','f4-serving.json')
                  and (not p.name.startswith('.env') or p.name == '.env.example'))


def verify_archive(path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Duplicate archive paths')
        manifest = json.loads(archive.read('HANDOFF_MANIFEST.json'))
        if set(names) != set(manifest['files']) | {'HANDOFF_MANIFEST.json'}:
            raise ValueError('Unexpected or missing archive files')
        for name, expected in manifest['files'].items():
            parts = PurePosixPath(name)
            if parts.is_absolute() or '..' in parts.parts or '\\' in name or ':' in name:
                raise ValueError('Unsafe archive path')
            if digest(archive.read(name)) != expected:
                raise ValueError('Checksum mismatch: '+name)
        if archive.testzip():
            raise ValueError('ZIP integrity failure')
    return len(manifest['files'])


def build(root=ROOT):
    folder = root/'releases'; folder.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    archive = folder/f'playnext-handoff-{stamp}.zip'
    files = selected_files(root)
    manifest = {'created_at_utc': datetime.now(timezone.utc).isoformat(),
                'scope': 'Source, documents and measured evidence. Rebuild data/models using README. No secrets, accounts, database, raw data or installed dependencies.',
                'files': {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in files}}
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(root).as_posix())
        z.writestr('HANDOFF_MANIFEST.json', json.dumps(manifest, ensure_ascii=False, indent=2))
    count = verify_archive(archive)
    checksum = digest(archive.read_bytes())
    archive.with_suffix('.sha256').write_text(f'{checksum}  {archive.name}\n', encoding='utf-8')
    print(f'PASS: {count} verified files; {archive}')
    return archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', type=Path)
    args = parser.parse_args()
    if args.verify:
        print(f'PASS: {verify_archive(args.verify)} verified files')
    else:
        build()
