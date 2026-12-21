@echo off
setlocal
cd /d "%~dp0"
where git >nul 2>nul || goto :nogit
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv
 if errorlevel 1 py -3.13 -m venv .venv
 if errorlevel 1 goto :fail
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install --upgrade pip setuptools wheel || goto :fail
"%PY%" -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128 || goto :fail
"%PY%" -m pip install -r requirements.txt || goto :fail
"%PY%" -c "import torch,sys; sys.exit(0 if 'cu' in torch.__version__ else 1)"
if errorlevel 1 (
 "%PY%" -m pip install --force-reinstall torch torchvision --index-url https://download.pytorch.org/whl/cu128
 if errorlevel 1 goto :fail
)
"%PY%" -m fooocus_qwen --setup-performance || goto :fail
"%PY%" -m fooocus_qwen --fetch-model || goto :fail
"%PY%" -m fooocus_qwen --setup-llm
"%PY%" -m fooocus_qwen --selftest
if errorlevel 1 echo Self-test reported issues. See report above.
echo Installation finished. Run start.bat.
pause
exit /b 0
:nogit
echo Git is required to install dependencies.
goto :fail
:fail
echo Installation failed. See the error above.
pause
exit /b 1
