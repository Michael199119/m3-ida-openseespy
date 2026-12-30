@echo off
cd /d "%~dp0"
if not exist .venv\listo4131.txt (
 echo Abra INICIAR_4131 y espere a que empiece el piloto.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -B avance.py
pause
