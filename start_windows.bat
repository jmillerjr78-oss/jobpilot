@echo off
title JobPilot Setup and Server
cd /d "%~dp0"

echo.
echo ==========================================
echo        JobPilot Local Server Setup
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo ERROR: Python was not found in your PATH.
  echo Reinstall Python and check "Add Python to PATH".
  pause
  exit /b 1
)

python --version
echo.

if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  python -m venv .venv
  if errorlevel 1 (
    echo.
    echo ERROR: Could not create the virtual environment.
    echo Python 3.14 may not be supported by one of the required packages.
    echo Installing Python 3.12 or 3.13 is recommended.
    pause
    exit /b 1
  )
)

echo Activating virtual environment...
call ".venv\Scripts\activate.bat"

echo Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 goto :error

echo Installing requirements...
python -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo Starting JobPilot...
echo Keep this window open while using the app.
echo Open http://127.0.0.1:8000 in your browser.
echo.

start "" http://127.0.0.1:8000
python -m uvicorn app:app --host 127.0.0.1 --port 8000

goto :end

:error
echo.
echo ==========================================
echo Installation failed.
echo Copy the error shown above and send it to me.
echo Python 3.12 or 3.13 is recommended if Python 3.14 fails.
echo ==========================================
pause

:end
