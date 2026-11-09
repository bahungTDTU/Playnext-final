"""Download official locked files in bounded HTTP ranges, verify SHA before install."""
import argparse
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen
from scripts.f1_common import ROOT, sha, save, now


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dependency-plan', required=True, type=Path)
    p.add_argument('--destination', required=True, type=Path)
    a = p.parse_args()
    plan = json.loads(a.dependency_plan.read_text())
    dest = ROOT / a.destination
    dest.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    transferred = 0
    files = {}
    try:
        for name, package in plan['packages'].items():
            spec = package['file']
            path = dest / spec['filename']
            if path.exists():
                if sha(path) != spec['digests']['sha256']:
                    raise ValueError('Completed dependency hash mismatch')
                files[name] = {'status': 'verified-reuse', 'bytes': path.stat().st_size}
                continue
            part = path.with_suffix(path.suffix + '.part')
            if part.exists():
                raise ValueError('Partial download exists; preserve and use fresh destination')
            with part.open('xb') as f:
                offset = 0
                while offset < spec['size']:
                    end = min(offset + 8 * 1024 * 1024, spec['size']) - 1
                    req = Request(spec['url'], headers={'Range': f'bytes={offset}-{end}'})
                    with urlopen(req, timeout=30) as response:
                        expected = f'bytes {offset}-{end}/{spec["size"]}'
                        if response.status != 206 or response.headers.get('Content-Range') != expected:
                            raise ValueError('Server did not honor exact bounded range')
                        remaining = end - offset + 1
                        while remaining:
                            data = response.read(min(262144, remaining))
                            if not data:
                                raise ValueError('Short dependency range')
                            transferred += len(data)
                            if transferred > plan['ceiling_bytes']:
                                raise ValueError('Dependency download ceiling exceeded')
                            f.write(data)
                            remaining -= len(data)
                    offset = end + 1
                    if time.perf_counter() - start > 600:
                        raise TimeoutError('Dependency download stage timeout')
            if part.stat().st_size != spec['size'] or sha(part) != spec['digests']['sha256']:
                raise ValueError('Downloaded dependency hash/size mismatch')
            part.rename(path)
            files[name] = {'status': 'verified', 'bytes': spec['size'], 'sha256': sha(path)}
            print(f'{name}: hash verified, {spec["size"]} bytes', flush=True)
        save(dest / 'download.json', {'status': 'passed', 'at_utc': now(), 'files': files,
                                     'transferred_bytes': transferred, 'elapsed_seconds': time.perf_counter() - start})
    except Exception as e:
        save(dest / 'download.json', {'status': 'failed', 'at_utc': now(), 'files': files,
                                     'transferred_bytes': transferred, 'elapsed_seconds': time.perf_counter() - start,
                                     'error': str(e)})
        raise
