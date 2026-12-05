@echo off
setlocal EnableExtensions
cd /d "%~dp0"
call "%~dp0setup.bat" --no-pause
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install "pytest>=8,<10"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -c "from PySide6.QtWidgets import QApplication; import hid"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pytest -q
if errorlevel 1 goto fail
echo [OK] All available tests passed.
pause
exit /b 0
:fail
echo [ERROR] Tests failed. See messages above.
pause
exit /b 1
