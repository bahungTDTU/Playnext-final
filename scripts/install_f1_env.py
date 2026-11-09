"""Install locked build tools first, then locked Spark without build isolation."""
import argparse
import json
from scripts.f1_common import ROOT, save
from scripts.monitor_f1 import measured


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--wheelhouse', help='Verified offline PyPI files; disables network resolution')
    a = parser.parse_args()
    output = ROOT / a.output
    output.mkdir(parents=True, exist_ok=True)
    lock = ROOT / 'requirements-bigdata.lock'
    build_lock = output / 'build-tools.lock'
    build_lock.write_text('\n'.join(line for line in lock.read_text().splitlines()
                                    if line.startswith(('wheel==', 'setuptools=='))) + '\n')
    python = str(ROOT / '.venv-bigdata/Scripts/python.exe')
    budgets = json.loads((ROOT / 'configs/final/f1-pilot.json').read_text())['budgets']
    common = [python, '-m', 'pip', 'install', '--disable-pip-version-check', '--no-cache-dir', '--require-hashes']
    if a.wheelhouse:
        common += ['--no-index', '--find-links', str(ROOT / a.wheelhouse)]
    build = measured(common + ['--no-deps', '-r', str(build_lock)], output / 'build-tools', budgets)
    if build['status'] != 'passed':
        raise SystemExit('Build tool install did not pass')
    runtime = measured(common + ['--no-build-isolation', '-r', str(lock), '--report', str(output / 'pip-report.json')],
                       output / 'runtime', budgets)
    save(output / 'verification.json', {'build_tools': build['status'], 'runtime': runtime['status']})
    if runtime['status'] != 'passed':
        raise SystemExit('Spark install did not pass')
