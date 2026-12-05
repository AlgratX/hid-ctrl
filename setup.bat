@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "SETUP_RC=1"
set "PY=.venv\Scripts\python.exe"
echo [HID-CTRL] Setting up the Python environment...
if exist "%PY%" goto check_venv
if exist ".venv" goto bad_venv

echo [1/3] Finding a supported Python interpreter...
py -3.12 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) and sys.maxsize > 2**32 else 1)" >nul 2>&1
if not errorlevel 1 goto create_312
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) and sys.maxsize > 2**32 else 1)" >nul 2>&1
if not errorlevel 1 goto create_py
python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) and sys.maxsize > 2**32 else 1)" >nul 2>&1
if not errorlevel 1 goto create_path
goto missing

:create_312
py -3.12 -m venv .venv
if errorlevel 1 goto create_failed
goto check_venv
:create_py
py -3 -m venv .venv
if errorlevel 1 goto create_failed
goto check_venv
:create_path
python -m venv .venv
if errorlevel 1 goto create_failed

:check_venv
echo [2/3] Checking virtual environment...
"%PY%" -c "import sys; sys.exit(0 if sys.version_info >= (3,10) and sys.maxsize > 2**32 else 1)"
if errorlevel 1 goto bad_venv
"%PY%" -m pip --version
if not errorlevel 1 goto install
"%PY%" -m ensurepip --upgrade
if errorlevel 1 goto pip_failed

:install
echo [3/3] Installing runtime dependencies...
"%PY%" -m pip --disable-pip-version-check --log "%~dp0setup-pip.log" install -r "%~dp0requirements.txt"
if errorlevel 1 goto pip_failed
"%PY%" -c "from PySide6.QtWidgets import QApplication; import hid; assert callable(hid.enumerate)"
if errorlevel 1 goto import_failed
set "SETUP_RC=0"
echo [OK] HID-CTRL environment is ready.
goto finish

:missing
echo [ERROR] No supported 64-bit Python 3.10+ found. Python 3.12 is recommended.
echo Install Python from https://www.python.org/downloads/windows/ and retry.
goto finish
:create_failed
echo [ERROR] Failed to create the virtual environment. See the error above.
echo If a partial .venv folder was created, remove it and retry.
goto finish
:bad_venv
echo [ERROR] Existing .venv is incomplete, incompatible, or no longer valid.
echo Remove only the .venv folder in this project, then run setup.bat again.
goto finish
:pip_failed
echo [ERROR] Dependency installation failed. Check the messages above.
echo Pip log: "%~dp0setup-pip.log"
goto finish
:import_failed
echo [ERROR] Dependencies were installed but could not be imported.
echo See the Python traceback above.
:finish
echo.
if "%SETUP_RC%"=="0" echo Setup completed successfully. You can now run start.bat.
if not "%SETUP_RC%"=="0" echo Setup failed. Please keep the error message for troubleshooting.
if /i not "%~1"=="--no-pause" pause
exit /b %SETUP_RC%
