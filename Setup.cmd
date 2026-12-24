@echo off
cd /d "%~dp0"
python -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
echo Ready. Open Start Community.cmd
pause
exit /b 0
:fail
echo Setup failed. Check Python and internet access.
pause
exit /b 1
