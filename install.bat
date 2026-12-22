@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
echo ==========================================
echo   Photo UI - Windows installation
echo ==========================================
set "PYEXE="
set "PYARGS="
call :find_python
if defined PYEXE goto install

echo Python 3.12 or 3.13 was not found.
echo Install 64-bit Python 3.12 from python.org, or use winget.
where winget >nul 2>nul
if errorlevel 1 goto manual
choice /C YN /M "Install Python 3.12 using winget now"
if errorlevel 2 goto manual
winget install --id Python.Python.3.12 --exact --source winget --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto manual
call :find_python
if not defined PYEXE goto manual

:install
echo Using "%PYEXE%" %PYARGS%
"%PYEXE%" %PYARGS% tools\install_windows.py %*
if errorlevel 1 goto failed
echo.
echo Installation finished. Run run.bat to open the browser UI.
pause
exit /b 0

:find_python
where py >nul 2>nul
if errorlevel 1 goto direct
py -3.12 -c "import sys; assert sys.version_info[:2] == (3,12)" >nul 2>nul
if not errorlevel 1 (
  set "PYEXE=py"
  set "PYARGS=-3.12"
  exit /b 0
)
py -3.13 -c "import sys; assert sys.version_info[:2] == (3,13)" >nul 2>nul
if not errorlevel 1 (
  set "PYEXE=py"
  set "PYARGS=-3.13"
  exit /b 0
)
:direct
for %%P in ("%LocalAppData%\Programs\Python\Python312\python.exe" "%ProgramFiles%\Python312\python.exe" "%LocalAppData%\Programs\Python\Python313\python.exe" "%ProgramFiles%\Python313\python.exe") do (
  if exist "%%~P" (
    "%%~P" -c "import sys; assert sys.version_info[:2] in ((3,12),(3,13))" >nul 2>nul
    if not errorlevel 1 (
      set "PYEXE=%%~P"
      exit /b 0
    )
  )
)
where python >nul 2>nul
if errorlevel 1 exit /b 0
python -c "import sys; assert sys.version_info[:2] in ((3,12),(3,13))" >nul 2>nul
if not errorlevel 1 set "PYEXE=python"
exit /b 0

:manual
echo.
echo Install 64-bit Python 3.12 from https://www.python.org/downloads/
echo Enable the Python launcher or add Python to PATH.
echo Close this window and run install.bat again.
pause
exit /b 1

:failed
echo.
echo Installation failed. See the error above.
echo Existing .venv was not deleted automatically.
pause
exit /b 1
