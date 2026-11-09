"""Create the lecturer submission from explicit source/report allowlists."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'submissions/midterm-20261004/project'
RUN = '20260915T050327853533Z-seed42'
OUTPUT = ROOT / 'releases/Playnext_Midterm_Group6_20261004_Submission.zip'
SOURCE_EXTENSIONS = {'.py', '.ps1', '.ts', '.tsx', '.css', '.html', '.svg', '.json', '.in', '.lock', '.ini', '.yml'}
IGNORED_DIRS = {'node_modules', 'dist', '__pycache__', '.pytest_cache', '.venv', '.git', '.codex', '.agents'}
ROOT_FILES = ('.env.example', '.python-version', 'docker-compose.yml', 'pytest.ini', 'requirements.in', 'requirements.lock')
SCRIPTS = ('survey_data.py', 'download_data.ps1', 'setup_local.py', 'start_local.ps1',
           'verify_m1.py', 'check_m2.py', 'benchmark_m3.py')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def selected_payload():
    payload = {}

    def add(source, name):
        if source.is_symlink() or not source.is_file():
            raise ValueError(f'Expected regular file: {source}')
        if name in payload:
            raise ValueError(f'Duplicate file: {name}')
        payload[name] = source.read_bytes()

    for name in ROOT_FILES:
        add(BASE / name, 'project/' + name)
    for directory in ('backend', 'frontend', 'ml', 'tests', 'configs'):
        for path in sorted((BASE / directory).rglob('*')):
            relative = path.relative_to(BASE)
            if (path.is_file() and path.suffix in SOURCE_EXTENSIONS
                    and not IGNORED_DIRS.intersection(relative.parts)):
                add(path, 'project/' + relative.as_posix())
    for name in SCRIPTS:
        add(BASE / 'scripts' / name, 'project/scripts/' + name)
    # Retain only the frozen research results cited by the reports.
    run_folder = BASE / 'experiments/m1' / RUN
    for path in sorted(run_folder.iterdir()):
        if path.suffix in {'.json', '.csv', '.png'}:
            add(path, 'project/' + path.relative_to(BASE).as_posix())
    payload['project/experiments/m1/latest.json'] = (json.dumps({'run_id': RUN}, indent=2) + '\n').encode()
    add(BASE / 'experiments/m3/20260918T065012656328Z/benchmark.json',
        'project/experiments/m3/20260918T065012656328Z/benchmark.json')
    payload['project/experiments/m3/latest.json'] = (
        json.dumps({'path': 'experiments/m3/20260918T065012656328Z'}, indent=2) + '\n').encode()

    add(ROOT / 'output/reports/Playnext_Midterm_TDTU_EN_Contributions.docx',
        'reports/Playnext_Midterm_TDTU_EN.docx')
    add(ROOT / 'output/reports/Playnext_Midterm_TDTU_EN_Contributions.pdf',
        'reports/Playnext_Midterm_TDTU_EN.pdf')
    add(BASE / 'output/reports/Playnext_IEEE_EN.pdf', 'reports/Playnext_IEEE_EN.pdf')
    # Flatten the editable LaTeX deliverable so its old README never enters a nested ZIP.
    add(BASE / 'output/reports/source/Playnext_IEEE_EN.tex', 'reports/latex/main.tex')
    add(BASE / 'output/reports/source/IEEEtran.cls', 'reports/latex/IEEEtran.cls')
    for name in ('history', 'protocol', 'ndcg', 'coverage'):
        add(BASE / f'output/reports/figures/{name}.pdf', f'reports/latex/figures/{name}.pdf')
    return payload


def verify(path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or archive.testzip() is not None:
            raise ValueError('Invalid ZIP entries')
        checksums = dict(line.split('  ', 1)[::-1] for line in archive.read('SHA256SUMS.txt').decode().splitlines())
        if set(names) != set(checksums) | {'SHA256SUMS.txt'}:
            raise ValueError('Manifest entries differ from archive')
        for name, expected in checksums.items():
            parts = PurePosixPath(name)
            if parts.is_absolute() or '..' in parts.parts or ':' in name or '\\' in name:
                raise ValueError('Unsafe archive path')
            if parts.suffix.casefold() in {'.md', '.zip'}:
                raise ValueError('Guides or nested archives are not permitted')
            if (set(parts.parts) & (IGNORED_DIRS | {'data', 'artifacts', 'docs', 'output'})):
                raise ValueError('Unwanted directory in submission')
            if any(token in name.casefold() for token in ('readme', 'agents', 'prompt', 'ban_giao', 'phan_cong', 'decisions', 'status', 'snapshot_midterm')):
                raise ValueError('Internal guidance in submission')
            if parts.name.startswith('.env') and parts.name != '.env.example':
                raise ValueError('Private environment file in submission')
            if digest(archive.read(name)) != expected:
                raise ValueError('Checksum mismatch: ' + name)
        required = {'reports/Playnext_Midterm_TDTU_EN.docx', 'reports/Playnext_Midterm_TDTU_EN.pdf',
                    'reports/Playnext_IEEE_EN.pdf', 'reports/latex/main.tex'}
        if not required.issubset(names):
            raise ValueError('Missing reports')
        with zipfile.ZipFile(__import__('io').BytesIO(archive.read('reports/Playnext_Midterm_TDTU_EN.docx'))) as docx:
            tree = ElementTree.fromstring(docx.read('word/document.xml'))
            text = '\n'.join(tree.itertext())
            for value in ('Team Contributions and Responsibilities', '523K0006', '523K0014'):
                if value not in text:
                    raise ValueError('Missing contribution content')
            rows = json.loads(archive.read(f'project/experiments/m1/{RUN}/metrics.json'))
            numeric_checks = 0
            for row in rows:
                if row['split'] == 'test' and row['cohort'] in ('common', 'short_observed') and row.get('users', 0):
                    for key in ['recall_at_10', 'ndcg_at_10'] + (['coverage_at_10'] if row['cohort'] == 'common' else []):
                        if f'{row[key]:.6f}' not in text:
                            raise ValueError('Report metric mismatch')
                        numeric_checks += 1
        return {'files': len(checksums), 'numeric_report_checks': numeric_checks,
                'guidance_files': 0, 'nested_archives': 0, 'word_contributions': True}


def build():
    payload = selected_payload()
    with zipfile.ZipFile(OUTPUT, 'x', zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(payload.items()):
            archive.writestr(name, data)
        archive.writestr('SHA256SUMS.txt', '\n'.join(digest(data) + '  ' + name for name, data in sorted(payload.items())) + '\n')
    evidence = verify(OUTPUT)
    evidence.update({'archive': OUTPUT.name, 'bytes': OUTPUT.stat().st_size,
                     'archive_sha256': digest(OUTPUT.read_bytes()),
                     'source': str(BASE.relative_to(ROOT)), 'scope': 'M0-M3, contribution Word34pages, IEEE5pages',
                     'code_tests': 'No code change; previous 04/10 verification retained; not rerun for packaging'})
    OUTPUT.with_suffix('.sha256').write_text(evidence['archive_sha256'] + '  ' + OUTPUT.name + '\n')
    # Packaging evidence is kept outside the lecturer ZIP.
    OUTPUT.with_suffix('.verification.json').write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', type=Path)
    args = parser.parse_args()
    if args.verify:
        print(json.dumps(verify(args.verify)))
    else:
        build()
