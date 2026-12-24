@echo off
cd /d "%~dp0"
set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
%PY% -c "import docx,reportlab,pypdf" 2>nul || echo Run Setup.cmd for document import and export.
%PY% -B community.pyw
if errorlevel 1 pause
