$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (-not (Test-Path -LiteralPath 'frontend/dist/index.html')) {
    Write-Host 'frontend 빌드가 없습니다. npm.cmd --prefix frontend ci 후 npm.cmd --prefix frontend run build를 실행하세요.'
    exit 1
}
& .venv/Scripts/python.exe -m uvicorn studio.api:app --host 127.0.0.1 --port 8502 --workers 1
