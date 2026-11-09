"""Read-only workspace inventory and source-package audit; never deletes files."""
import argparse
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path
from scripts.package_project import selected_files

ROOT = Path(__file__).resolve().parents[1]


def audit(destination):
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=False)
    totals = defaultdict(lambda: [0, 0])
    candidates = defaultdict(lambda: [0, 0])
    errors, skipped = [], []
    def walk_error(exc):
        errors.append({'path': str(exc.filename), 'error': type(exc).__name__})
    for folder, dirs, files in os.walk(ROOT, followlinks=False, onerror=walk_error):
        base = Path(folder)
        for name in list(dirs):
            p = base / name
            if p.is_symlink() or (p.stat().st_file_attributes & 0x400):
                dirs.remove(name)
                skipped.append(p.relative_to(ROOT).as_posix())
        for name in files:
            p = base / name
            try:
                if p.is_symlink():
                    skipped.append(p.relative_to(ROOT).as_posix())
                    continue
                rel = p.relative_to(ROOT)
                size = p.stat().st_size
                totals[rel.parts[0]][0] += 1
                totals[rel.parts[0]][1] += size
                if len(rel.parts) > 2 and rel.parts[0] in ('tmp', 'output'):
                    key = '/'.join(rel.parts[:2])
                    totals[key][0] += 1
                    totals[key][1] += size
                # Only disposable caches, not installed environments or historical evidence.
                for marker in ('__pycache__', '.pytest_cache', 'node_modules'):
                    if marker in rel.parts:
                        key = Path(*rel.parts[:rel.parts.index(marker)+1]).as_posix()
                        candidates[key][0] += 1
                        candidates[key][1] += size
                        break
            except OSError as exc:
                errors.append({'path': str(p.relative_to(ROOT)), 'error': type(exc).__name__})
    selected = selected_files(ROOT)
    names = {p.relative_to(ROOT).as_posix() for p in selected}
    required = ['docker/f1.Dockerfile', 'output/reports/final-progress-20261031/Playnext_Progress_EN_20261031.docx',
                'output/reports/final-progress-20261031/Playnext_Two_Speakers_15min_EN.docx',
                'output/final/f5/20261031-stability/acceptance.json', 'configs/f4-serving.json']
    pins = []
    receipt = ROOT / 'output/final/f5/20261031-stability/acceptance.json'
    for name, expected in json.loads(receipt.read_text(encoding='utf-8'))['sha256'].items():
        path = ROOT / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        pins.append({'path': name, 'match': actual == expected})
    result = {
        'scope': 'Read-only inventory; source allowlist audit; no deletion or final submission acceptance',
        'root': str(ROOT), 'scan_errors': errors, 'skipped_links': skipped,
        'inventory': [{'path': k, 'files': v[0], 'bytes': v[1]} for k,v in sorted(totals.items())],
        'cleanup_candidates': [{'path': k, 'files': v[0], 'bytes': v[1],
                                'action': 'REVIEW ONLY; dependencies need reinstall, caches regenerate'}
                               for k,v in sorted(candidates.items())],
        'source_package_files': len(names), 'source_package_bytes': sum(p.stat().st_size for p in selected),
        'source_package_exclusions': {name: {'exists': (ROOT/name).is_file(), 'selected': name in names} for name in required},
        'forbidden_path_matches': sorted(n for n in names if any(x in Path(n).parts for x in
                                   ('.env', 'node_modules', '.venv', 'raw', '__pycache__'))),
        'stability_receipt_hash_checks': pins,
        'security_limit': 'Filename exclusion only; not a complete secret/content scan',
        'deleted_files': 0,
    }
    (destination/'inventory.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    (destination/'source-allowlist.txt').write_text('\n'.join(sorted(names))+'\n', encoding='utf-8')
    print(json.dumps({'files': sum(v[0] for k,v in totals.items() if '/' not in k), 'GiB': sum(v[1] for k,v in totals.items() if '/' not in k)/2**30,
                      'candidate_GiB': sum(v[1] for v in candidates.values())/2**30,
                      'errors': len(errors), 'hash_failures': sum(not x['match'] for x in pins)}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    audit(parser.parse_args().output)
