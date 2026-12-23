@echo off
cd /d "%~dp0"
echo Setting up Kumark...
where py >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Install Python 3.12 from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
if not exist .venv (
  py -3 -m venv .venv
)
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Installing packages failed. Check the internet connection and try again.
  pause
  exit /b 1
)
if not exist .env copy .env.example .env >nul
echo.
echo Done. Double-click run.bat to start Kumark.
pause
