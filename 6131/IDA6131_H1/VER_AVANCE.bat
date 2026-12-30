@echo off
cd /d "%~dp0"
if not exist .venv\listo6131.txt (
 echo Abra INICIAR_6131 y espere a que empiece el piloto.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -B avance.py
pause
