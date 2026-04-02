@echo off
REM Video AI Dataset Generator - Windows Launcher
REM This script starts the web application

cd /d "%~dp0"

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║     Video AI Dataset Generator - Web Application           ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Starting server...
echo.

REM Activate virtual environment and run Flask app
call venv\Scripts\activate.bat
python flask_app\app.py

pause
