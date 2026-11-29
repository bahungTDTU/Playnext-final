param([switch]$LocalPostgres, [ValidateRange(1, 65535)][int]$Port = 8000)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path '.venv/Scripts/python.exe')) { throw 'Create .venv and install backend/requirements.lock first; see README.' }
& .venv/Scripts/python.exe scripts/setup_local.py
if ($LASTEXITCODE -ne 0) { throw 'Environment setup failed' }
if (-not $LocalPostgres) {
    & docker compose up -d --wait db
    if ($LASTEXITCODE -ne 0) { throw 'Start Docker Desktop and retry, or use -LocalPostgres with an existing PostgreSQL DATABASE_URL.' }
}
& .venv/Scripts/python.exe -m alembic -c backend/alembic.ini upgrade head
if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
Push-Location frontend
try {
    & npm.cmd ci --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw 'npm ci failed' }
    & npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed' }
} finally { Pop-Location }
& .venv/Scripts/python.exe -m scripts.serve_local --port $Port
exit $LASTEXITCODE
