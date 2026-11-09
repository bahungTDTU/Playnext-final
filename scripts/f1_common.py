"""Shared I/O and budgets, never model fitting or serving activation."""
import ast
import gzip
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
GIB = 1024 ** 3


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def signature(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.new')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


def literal_rows(path, max_line):
    """Bound expanded line allocation; read to EOF for gzip CRC, no eval."""
    with gzip.open(path, 'rb') as f:
        index = 0
        while True:
            line = f.readline(max_line + 1)
            if not line:
                return
            index += 1
            if len(line) > max_line:
                raise ValueError(f'{Path(path).name}:{index}: literal line budget exceeded')
            try:
                row = ast.literal_eval(line.decode('utf-8'))
                if not isinstance(row, dict):
                    raise ValueError('expected dictionary')
            except (ValueError, SyntaxError, UnicodeError, RecursionError) as e:
                raise ValueError(f'{Path(path).name}:{index}: invalid literal dictionary') from e
            yield index, row, len(line)


def chunks_rows(directory, manifest, kind):
    for chunk in manifest['chunks'][kind]:
        with (Path(directory) / chunk['path']).open(encoding='utf-8') as f:
            for line in f:
                yield json.loads(line)


def verify_conversion(directory):
    directory = Path(directory)
    m = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
    for kind, chunks in m['chunks'].items():
        for chunk in chunks:
            path = directory / chunk['path']
            if not path.resolve().is_relative_to(directory.resolve()):
                raise ValueError('Chunk path escaped conversion directory')
            if sha(path) != chunk['sha256'] or path.stat().st_size != chunk['bytes']:
                raise ValueError(f'Chunk hash/size mismatch: {kind}')
            with path.open(encoding='utf-8') as f:
                count = sum(1 for line in f if isinstance(json.loads(line), dict))
            if count != chunk['rows']:
                raise ValueError(f'Chunk count mismatch: {kind}')
    return m


def safe_run_id(value):
    import re
    if not re.fullmatch(r'f1-[a-z0-9-]{3,80}', value):
        raise ValueError('run-id must start f1- and contain only lowercase letters/digits/hyphens')
    return value
