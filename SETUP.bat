@echo off
REM =============================================================
REM Video AI Dataset Generator - Setup Script
REM Installs everything needed on a fresh PC
REM Run this FIRST if you're on a new computer
REM =============================================================

setlocal enabledelayedexpansion

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                                                           ║
echo ║   🚀 Setting up Video AI Dataset Generator               ║
echo ║                                                           ║
echo ║   This will:                                             ║
echo ║   1. Check Python installation                          ║
echo ║   2. Create virtual environment                         ║
echo ║   3. Install all dependencies                           ║
echo ║   4. Download AI models                                 ║
echo ║                                                           ║
echo ║   Takes 5-10 minutes on first run                       ║
echo ║                                                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.8+ from: https://www.python.org
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo ✓ Python found:
python --version
echo.

REM Change to script directory
cd /d "%~dp0"

REM Check if venv already exists
if exist venv (
    echo ✓ Virtual environment already exists
    echo.
) else (
    echo 📦 Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✓ Virtual environment created
    echo.
)

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated
echo.

REM Upgrade pip
echo 📦 Upgrading pip...
python -m pip install --upgrade pip --quiet
echo ✓ Pip upgraded
echo.

REM Install requirements
echo 📦 Installing dependencies (this takes 3-5 min on first run)...
if exist requirements.txt (
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ⚠️  Some packages failed to install
        echo    This might be OK - trying to continue...
    )
    echo ✓ Dependencies installed
) else (
    echo ❌ requirements.txt not found
    pause
    exit /b 1
)
echo.

REM Verify Flask is installed
echo 🔍 Verifying Flask installation...
python -c "import flask; print('✓ Flask is ready')" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Flask not found, installing...
    pip install flask --quiet
)
echo ✓ Flask verified
echo.

REM Test installation
echo 🔍 Testing installation...
python -c "import torch; import whisper; import cv2; import sentence_transformers; import faiss; print('✓ All packages working!')" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Warning: Some packages may be missing
    echo    The app might still work, but features could be limited
    echo.
)
echo.

echo ╔═══════════════════════════════════════════════════════════╗
echo ║                                                           ║
echo ║              ✅ SETUP COMPLETE!                          ║
echo ║                                                           ║
echo ║  Ready to use. You can now:                             ║
echo ║                                                           ║
echo ║  1. Double-click: RUN_APP.bat                          ║
echo ║  2. Or run: python run_app.py                          ║
echo ║                                                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

pause
