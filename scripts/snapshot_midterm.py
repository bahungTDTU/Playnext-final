"""Local source/evidence snapshot; intentionally excludes secrets, raw and models."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ROOTS = ('backend', 'frontend', 'ml', 'scripts', 'tests', 'configs', 'docs', 'experiments', 'output/playwright')
EXCLUDED = {'node_modules', 'dist', '__pycache__', '.pytest_cache'}
EXTENSIONS = {'.py', '.ps1', '.md', '.json', '.lock', '.in', '.toml', '.ini', '.yaml', '.yml', '.ts', '.tsx', '.css', '.html', '.svg', '.png', '.txt'}


def main():
    selected = {p for p in ROOT.iterdir() if p.is_file() and (p.suffix in EXTENSIONS or p.name in ('.env.example', '.gitignore', '.python-version'))}
    for name in ROOTS:
        for path in (ROOT/name).rglob('*'):
            if path.is_file() and path.suffix in EXTENSIONS and not EXCLUDED.intersection(path.relative_to(ROOT).parts):
                selected.add(path)
    selected = sorted(selected)
    assert all(p.name != '.env' and 'data' != p.relative_to(ROOT).parts[0] and 'artifacts' != p.relative_to(ROOT).parts[0] for p in selected)
    folder = ROOT/'releases'
    folder.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    archive = folder/f'midterm-{stamp}.zip'
    hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in selected}
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in selected:
            z.write(path, path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert all(hashlib.sha256(z.read(name)).hexdigest() == digest for name, digest in hashes.items())
    manifest = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'archive': archive.name,
                'archive_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'files': hashes,
                'scope': 'Source and evidence only; no .env, raw/processed dataset, models, runtime dependencies or DB volume. Not a Git tag or production backup.'}
    (folder/f'midterm-{stamp}.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(f'Verified {len(selected)} files: {archive}')


if __name__ == '__main__':
    main()
