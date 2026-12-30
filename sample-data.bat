@echo off
cd /d "%~dp0"
if not exist .venv (
  echo Run setup.bat first.
  pause
  exit /b 1
)
.venv\Scripts\python -m station.sample_data %*
pause
