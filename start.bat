@echo off
setlocal EnableExtensions
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto setup
".venv\Scripts\python.exe" -c "import PySide6, hid" >nul 2>&1
if not errorlevel 1 goto run
:setup
call "%~dp0setup.bat" --no-pause
if errorlevel 1 goto fail
:run
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo [ERROR] HID-CTRL could not start. See messages above.
pause
exit /b 1
