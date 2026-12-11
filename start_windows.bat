
@echo off
title ROHIT GYM SERVER

cd /d "%~dp0"

echo ==================================
echo       ROHIT GYM STARTING
echo ==================================

if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    pause
    exit /b 1
)

echo Starting Gym Automations...
start "Gym automations" cmd /k ""%~dp0venv\Scripts\python.exe" manage.py run_automations --loop"

echo Collecting Static Files...
venv\Scripts\python.exe manage.py collectstatic --noinput

echo Starting Waitress Server...
venv\Scripts\python.exe -m waitress --listen=0.0.0.0:8000 config.wsgi:application

pause
