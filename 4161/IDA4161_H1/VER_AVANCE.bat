@echo off
cd /d "%~dp0"
if not exist .venv\listo4161.txt (
 echo Abra INICIAR_4161 y espere a que empiece el piloto.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -B avance.py
pause
