param([switch]$LocalPostgres, [ValidateRange(1,65535)][int]$Port=8012)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
function Run([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program exited with $LASTEXITCODE" }
}
if (!(Test-Path 'HANDOFF_MANIFEST.json')) {throw 'Extract the final submission ZIP first.'}
$python = '.venv/Scripts/python.exe'
if (!(Test-Path $python)) {Run 'py' @('-3.11','-m','venv','.venv')}
Run $python @('-m','pip','install','--disable-pip-version-check','-r','backend/requirements.lock')
if (!$LocalPostgres) {
    if (!(Test-Path '.env')) {
        Run $python @('scripts/setup_local.py','--port','55433')
    }
    Run 'docker' @('compose','-p','playnext-final-submission','up','-d','--wait','db')
}
Run $python @('-m','alembic','-c','backend/alembic.ini','upgrade','head')
Run $python @('-m','scripts.serve_local','--discovery','--port',"$Port")
