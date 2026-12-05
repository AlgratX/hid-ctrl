@echo off
setlocal EnableExtensions
cd /d "%~dp0"
call "%~dp0setup.bat" --no-pause
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -c "from PySide6.QtWidgets import QApplication; import hid"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pytest -q
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --windowed --name "HID-CTRL" --icon "hid_ctrl\assets\logo.ico" --add-data "hid_ctrl\assets;hid_ctrl\assets" --hidden-import hid main.py
if errorlevel 1 goto fail
if not exist "dist\HID-CTRL.exe" goto fail
echo [OK] Built: "%CD%\dist\HID-CTRL.exe"
pause
exit /b 0
:fail
echo [ERROR] Build failed. See messages above.
pause
exit /b 1
