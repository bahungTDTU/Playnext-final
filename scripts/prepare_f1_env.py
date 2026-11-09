"""Freeze exact PyPI file hashes/sizes before any dependency installation."""
import argparse
import json
from urllib.request import urlopen
from scripts.f1_common import ROOT, save, now


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    a = parser.parse_args()
    pins = {'pyspark': '4.0.4', 'py4j': '0.10.9.9', 'wheel': '0.45.1', 'setuptools': '80.9.0'}
    packages = {}
    lines = ['# Exact runtime + build tool pins; hashes from official PyPI JSON.',
             '# Python3.11/Java17+; no pandas/Arrow/UDF dependency needed for native SQL ETL.']
    for name, version in pins.items():
        url = f'https://pypi.org/pypi/{name}/{version}/json'
        with urlopen(url, timeout=30) as response:
            metadata = json.loads(response.read(2 * 1024 * 1024))
        files = metadata['urls']
        selected = next((f for f in files if f['filename'].endswith('py2.py3-none-any.whl') or
                         f['filename'].endswith('py3-none-any.whl')), None)
        selected = selected or next(f for f in files if f['packagetype'] == 'sdist')
        packages[name] = {'version': version, 'metadata_url': url,
                          'requires_python': metadata['info']['requires_python'],
                          'requires_dist': metadata['info']['requires_dist'],
                          'file': {k: selected[k] for k in ('filename', 'size', 'url', 'digests')}}
        lines.append(f'{name}=={version} --hash=sha256:{selected["digests"]["sha256"]}')
    size = sum(p['file']['size'] for p in packages.values())
    plan = json.loads((ROOT / 'configs/final/f1-pilot.json').read_text(encoding='utf-8'))
    if size > plan['budgets']['dependency_download_ceiling_bytes']:
        raise ValueError('Dependency download budget exceeded')
    lock = ROOT / 'requirements-bigdata.lock'
    if lock.exists():
        raise ValueError('Lock already exists; refuse to overwrite')
    lock.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    save(ROOT / a.output, {'status': 'frozen', 'at_utc': now(), 'packages': packages,
                           'download_bytes': size, 'ceiling_bytes': plan['budgets']['dependency_download_ceiling_bytes'],
                           'docs': ['https://spark.apache.org/docs/4.0.4/api/python/getting_started/install.html',
                                    'https://spark.apache.org/releases/spark-release-4-0-4.html']})
    print(f'Pinned {len(packages)} packages, download {size} bytes within budget')
