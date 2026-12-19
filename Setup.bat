@echo off
cd /d "%~dp0"
echo Setting up SRMS...
python -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo Setup completed successfully.
pause
exit /b 0
:failed
echo Setup failed. Check Python installation and errors above.
pause
exit /b 1
