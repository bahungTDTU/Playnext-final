"""Bounded 1MiB official PyPI ranges; 32 I/O slots, hash-checked resumable chunks."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen
from scripts.f1_common import ROOT, sha, signature, save, now


def download(plan_path, destination):
    plan = json.loads(Path(plan_path).read_text())
    dest = Path(destination)
    dest.mkdir(parents=True, exist_ok=True)
    checkpoint = dest / 'ranges.json'
    fingerprint = signature(plan)
    if checkpoint.exists():
        state = json.loads(checkpoint.read_text())
        if state['fingerprint'] != fingerprint:
            raise ValueError('Dependency resume plan mismatch')
    else:
        state = {'status': 'running', 'fingerprint': fingerprint, 'chunks': {}, 'events': []}
    start = time.perf_counter()
    new_bytes = reused_bytes = 0
    try:
        for name, package in plan['packages'].items():
            spec = package['file']
            path = dest / spec['filename']
            if path.exists():
                if sha(path) != spec['digests']['sha256']:
                    raise ValueError('Dependency hash mismatch')
                continue
            folder = dest / (name + '-ranges')
            folder.mkdir(exist_ok=True)
            ranges = [(offset, min(offset + 1048576, spec['size']) - 1) for offset in range(0, spec['size'], 1048576)]
            pending = []
            for begin, end in ranges:
                key = f'{name}/{begin}'
                piece = folder / f'{begin:012d}.bin'
                if key in state['chunks']:
                    c = state['chunks'][key]
                    if sha(piece) != c['sha256'] or piece.stat().st_size != end - begin + 1:
                        raise ValueError('Resumed dependency chunk hash/size mismatch')
                    reused_bytes += piece.stat().st_size
                else:
                    pending.append((begin, end, piece, key))

            def fetch(cell):
                begin, end, piece, key = cell
                if time.perf_counter() - start > 590:
                    raise TimeoutError('Download time budget')
                with urlopen(Request(spec['url'], headers={'Range': f'bytes={begin}-{end}'}), timeout=20) as response:
                    if response.status != 206 or response.headers.get('Content-Range') != f'bytes {begin}-{end}/{spec["size"]}':
                        raise ValueError('Unbounded dependency response')
                    data = response.read(end - begin + 1)
                if len(data) != end - begin + 1:
                    raise ValueError('Short dependency range')
                # At most 32 MiB response buffers concurrently; immutable committed pieces.
                with piece.open('xb') as f:
                    f.write(data)
                return key, {'sha256': sha(piece), 'bytes': len(data)}

            with ThreadPoolExecutor(max_workers=32) as pool:
                futures = [pool.submit(fetch, cell) for cell in pending]
                for future in as_completed(futures):
                    key, chunk = future.result()
                    state['chunks'][key] = chunk
                    new_bytes += chunk['bytes']
                    if new_bytes > plan['ceiling_bytes']:
                        raise ValueError('Dependency download ceiling')
                    save(checkpoint, state)
                    if len(state['chunks']) % 32 == 0:
                        print(f'{name}: {len(state["chunks"])} committed ranges', flush=True)
            partial = path.with_suffix(path.suffix + '.part')
            with partial.open('xb') as target:
                for begin, _ in ranges:
                    with (folder / f'{begin:012d}.bin').open('rb') as source:
                        while data := source.read(262144):
                            target.write(data)
            if sha(partial) != spec['digests']['sha256'] or partial.stat().st_size != spec['size']:
                raise ValueError('Full dependency SHA256/size mismatch')
            partial.rename(path)
            print(f'{name}: full SHA256 verified', flush=True)
        state.update(status='passed', at_utc=now(), new_bytes=new_bytes, reused_bytes=reused_bytes,
                     elapsed_seconds=time.perf_counter() - start,
                     concurrency=32, chunk_bytes=1048576)
        save(checkpoint, state)
    except Exception as e:
        state.update(status='failed', at_utc=now(), error=str(e), new_bytes=new_bytes,
                     elapsed_seconds=time.perf_counter() - start)
        save(checkpoint, state)
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dependency-plan', type=Path, required=True)
    p.add_argument('--destination', type=Path, required=True)
    a = p.parse_args()
    download(ROOT / a.dependency_plan, ROOT / a.destination)
