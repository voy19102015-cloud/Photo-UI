@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo The .venv environment was not found.
  echo Run install.bat once first.
  pause
  exit /b 1
)
"%PYTHON%" -c "import torch" >nul 2>nul
if errorlevel 1 (
  echo The Python environment is broken. Run install.bat again.
  pause
  exit /b 1
)
"%PYTHON%" -c "import torch; print('CUDA:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'not detected')"
echo.
echo Starting the web interface...
"%PYTHON%" -m fooocus_qwen --open-browser %*
exit /b %errorlevel%
