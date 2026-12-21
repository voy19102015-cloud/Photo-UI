@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Environment not found. Run install.bat first.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -m fooocus_qwen.local_launcher --open-browser --lang ru --host 127.0.0.1 --no-pin-memory --no-preload %*
if errorlevel 1 (
 echo Launch failed. See the error above.
 pause
 exit /b 1
)
