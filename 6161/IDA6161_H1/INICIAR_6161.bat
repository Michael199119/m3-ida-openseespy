@echo off
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto deps
py -3.12 -m venv .venv
if errorlevel 1 goto fallo
:deps
if exist .venv\listo6161.txt goto ejecutar
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fallo
echo OK>.venv\listo6161.txt
:ejecutar
"%PY%" -B iniciar.py
if errorlevel 1 goto fallo
pause
exit /b 0
:fallo
echo Ejecucion detenida. Conserve los archivos y revise el mensaje anterior.
pause
exit /b 1
