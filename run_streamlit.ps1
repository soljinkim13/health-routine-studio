$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
# React API 서버와 같은 Chroma DB를 동시에 열 수 없습니다. 먼저 다른 서버를 종료하세요.
& .venv/Scripts/python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8502 --browser.gatherUsageStats false
