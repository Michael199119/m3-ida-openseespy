@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Inicie primero el arquetipo. & pause & exit /b 1)
".venv\Scripts\python.exe" -B graficar_ida.py
pause
