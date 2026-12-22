@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
echo ==========================================
echo   Fooocus Qwen - Windows installation
echo   Native BAT launcher (no PowerShell)
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher "py" was not found. Install Python 3.12 or 3.13 first.
  pause
  exit /b 1
)
py -3.12 tools\install_windows.py %*
if errorlevel 1 (
  echo.
  echo Python 3.12 install attempt failed. Removing its partial virtual environment...
  if exist .venv rmdir /s /q .venv
  echo Trying Python 3.13...
  py -3.13 tools\install_windows.py %*
)
if errorlevel 1 (
  echo.
  echo Installation failed. See the error above.
  pause
  exit /b 1
)
echo.
echo Installation finished. Run run.bat to open the browser UI.
pause
