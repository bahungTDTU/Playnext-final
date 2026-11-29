$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
py -3.11 scripts/package_project.py
if ($LASTEXITCODE -ne 0) { throw 'Packaging failed. See output above.' }
Write-Host 'Send the newest releases/playnext-handoff-*.zip and matching .sha256 to your teammate. Start with BAN_GIAO.md inside the ZIP.'
