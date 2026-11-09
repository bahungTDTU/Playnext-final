"""Re-run meaningful M0 checks and retain machine-readable command evidence."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    evidence = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'commands': []}
    def run(arguments):
        result = subprocess.run([sys.executable, *arguments], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        evidence['commands'].append({'arguments': arguments, 'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)

    try:
        run(['-m', 'unittest', 'discover', '-s', 'tests', '-v'])
        snapshots = []
        for _ in range(2):
            run(['scripts/survey_data.py'])
            snapshots.append(json.loads((ROOT / 'experiments/m0/manifest.json').read_text(encoding='utf-8'))['outputs'])
        if snapshots[0] != snapshots[1]:
            raise AssertionError('Processed hashes differ between identical runs')
        evidence['reproducible_output_hashes'] = snapshots[0]
        run(['-m', 'scripts.verify_sample'])
        evidence['status'] = 'passed'
    except Exception as exc:
        evidence['status'] = 'failed'
        evidence['error'] = str(exc)
        raise
    finally:
        path = ROOT / 'experiments/m0/verification.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('M0 verification passed: unit tests, two reproducible surveys, independent artifact checks.')


if __name__ == '__main__':
    main()
