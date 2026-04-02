@echo off
REM RAG System Launcher
REM This script starts the RAG query system

echo.
echo ======================================
echo   RAG Trading AI - Query System
echo ======================================
echo.

REM Check if Python environment exists
if not exist "..\venv\Scripts\python.exe" (
    echo ERROR: Python environment not found!
    echo Please run SETUP.bat from the main project folder first.
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
call ..\venv\Scripts\activate.bat

REM Start RAG server
echo Starting RAG server on http://localhost:5001
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
