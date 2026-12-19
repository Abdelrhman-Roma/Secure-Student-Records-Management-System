@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Please run Setup.bat first.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m PythonApp.main
pause
