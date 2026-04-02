@echo off
REM Video AI Dataset Pipeline - Easy Launcher
REM This batch file activates the environment and runs the pipeline

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found at venv\Scripts\activate.bat
    echo Please ensure you are in the correct project directory
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Show menu
cls
echo.
echo ========================================
echo Video AI Dataset Pipeline Launcher
echo ========================================
echo.
echo Usage:
echo   1. Run full pipeline:
echo      pipeline.py "path\to\video.mp4"
echo.
echo   2. Run specific step:
echo      pipeline.py "path\to\video.mp4" --step 1
echo.
echo   3. Custom output directory:
echo      pipeline.py "path\to\video.mp4" --output output_name
echo.
echo   4. Show help:
echo      pipeline.py --help
echo.
echo Example: Process D:\ITPM\video.mp4
echo   python pipeline.py "D:\ITPM\video.mp4"
echo.
echo ========================================
echo.

REM Keep command prompt open
echo Type 'python pipeline.py --help' for more options
echo Type 'exit' to close this window
echo.
