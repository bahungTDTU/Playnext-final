"""Generate local DB secret once; never print or overwrite an existing .env."""
import argparse
from pathlib import Path
import secrets

parser = argparse.ArgumentParser()
parser.add_argument('--port', type=int, default=55432)
port = parser.parse_args().port
if not 1 <= port <= 65535:
    parser.error('Invalid database port')
root = Path(__file__).resolve().parents[1]
path = root / '.env'
if path.exists():
    print('Preserving existing .env')
else:
    password = secrets.token_hex(24)
    example = (root / '.env.example').read_text().replace(':55432/', f':{port}/').replace('POSTGRES_PORT=55432', f'POSTGRES_PORT={port}')
    with path.open('x', encoding='utf-8') as handle:
        handle.write(example.replace('replace-with-random-local-password', password))
    print('Created .env with random local DB secret (not displayed)')
