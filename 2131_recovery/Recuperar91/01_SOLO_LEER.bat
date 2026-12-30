@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
if errorlevel 1 goto fin
set "P=.venv\Scripts\python.exe"
"%P%" -c "import numpy,openseespy.opensees,matplotlib,scipy" 2>nul
if errorlevel 1 "%P%" -m pip install -r requirements.txt
if errorlevel 1 goto fin
"%P%" -B recuperar.py --leer
:fin
pause
