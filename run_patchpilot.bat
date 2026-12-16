@echo off
setlocal
cd /d "%~dp0"

if not "%~1"=="" (
    python -m streamlit run app.py --server.headless true --server.port %~1
    exit /b %ERRORLEVEL%
)

python launch.py
