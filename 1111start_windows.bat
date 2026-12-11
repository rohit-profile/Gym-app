@echo off
rem Starts the web app and the automation runner (no Redis needed). Keep both windows open.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
start "Gym automations" cmd /k python manage.py run_automations --loop
python manage.py collectstatic --noinput
waitress-serve --listen=0.0.0.0:8000 config.wsgi:application
