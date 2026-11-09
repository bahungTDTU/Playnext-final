"""Prepare an allowlisted context and build the documented local Linux fallback."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
from scripts.f1_common import ROOT, sha, save, GIB


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wheelhouse', type=Path, required=True)
    p.add_argument('--context', type=Path, required=True)
    p.add_argument('--image', default='playnext-f1:20261004')
    a = p.parse_args()
    context = (ROOT / a.context).resolve()
    if not context.is_relative_to(ROOT / 'output') or context.exists():
        raise ValueError('Use a new context under project output/; no overwrite')
    config = json.loads((ROOT / 'configs/final/f1-docker.json').read_text())
    image = json.loads(subprocess.check_output(['docker', 'image', 'inspect', config['jdk_cached_image']]))[0]
    if image['Id'] != config['jdk_cached_image_id']:
        raise ValueError('Cached JDK image ID mismatch; freeze/audit a new runtime before build')
    context.mkdir(parents=True)
    deps = context / 'deps'
    deps.mkdir()
    files = [x for x in (ROOT / a.wheelhouse).iterdir() if x.is_file() and x.suffix in ('.gz', '.whl')]
    if len(files) != 4 or sum(p.stat().st_size for p in files) > GIB:
        raise ValueError('Expected four locked dependency files within 1GiB')
    for file in files:
        shutil.copy2(file, deps / file.name)
    lock = ROOT / 'requirements-bigdata.lock'
    shutil.copy2(lock, context / lock.name)
    (context / 'build-tools.lock').write_text('\n'.join(l for l in lock.read_text().splitlines()
                                                     if l.startswith(('setuptools==', 'wheel=='))) + '\n')
    shutil.copy2(ROOT / 'docker/f1.Dockerfile', context / 'Dockerfile')
    scripts = context / 'scripts'
    scripts.mkdir()
    for name in ('spark_f1.py', 'f1_common.py', 'reference_f1.py', 'survey_data.py', 'f1_linux_monitor.py'):
        shutil.copy2(ROOT / 'scripts' / name, scripts / name)
    container = 'playnext-f1-jdk-export-local'
    subprocess.run(['docker', 'create', '--name', container, '--network', 'none', image['Id']], check=True)
    try:
        subprocess.run(['docker', 'cp', container + ':/opt/java/openjdk', str(context / 'java')], check=True)
    finally:
        subprocess.run(['docker', 'rm', container], check=True)
    save(context / 'context-manifest.json', {'scope': 'Allowlisted code/locked dependencies/JDK; no env/raw/accounts/DB',
                                           'files': {p.relative_to(context).as_posix(): sha(p) for p in context.rglob('*') if p.is_file()}})
    subprocess.run(['docker', 'build', '--progress', 'plain', '--tag', a.image, str(context)], check=True)


if __name__ == '__main__':
    main()
