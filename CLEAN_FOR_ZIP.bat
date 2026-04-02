@echo off
REM =============================================================
REM Clean Project for Portability
REM Removes non-portable folders before zipping
REM =============================================================

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║                                                           ║
echo ║  🧹 Cleaning project for portability...                 ║
echo ║                                                           ║
echo ║  This will delete:                                       ║
echo ║  - venv/            (will be recreated on new PC)        ║
echo ║  - frames/          (regenerated from video)             ║
echo ║  - models/          (redownloaded automatically)         ║
echo ║  - output/          (user-specific results)              ║
echo ║  - __pycache__/     (Python cache)                       ║
echo ║                                                           ║
echo ║  Before: ~5-10 GB                                       ║
echo ║  After:  ~50-100 MB (portable!)                         ║
echo ║                                                           ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

REM Change to script directory
cd /d "%~dp0"

REM Confirm
setlocal enabledelayedexpansion
set /p confirm="Continue? (Yes/No): "

if /i not "%confirm%"=="Yes" (
    if /i not "%confirm%"=="Y" (
        echo Cancelled.
        exit /b 0
    )
)

echo.
echo 🧹 Cleaning...

REM Delete folders
if exist venv (
    echo  Deleting venv/...
    rmdir /s /q venv 2>nul
)

if exist frames (
    echo  Deleting frames/...
    rmdir /s /q frames 2>nul
)

if exist models (
    echo  Deleting models/...
    rmdir /s /q models 2>nul
)

if exist output (
    echo  Deleting output/...
    rmdir /s /q output 2>nul
)

if exist __pycache__ (
    echo  Deleting __pycache__/...
    rmdir /s /q __pycache__ 2>nul
)

REM Remove pycache from subdirectories
for /r . %%d in (__pycache__) do (
    if exist "%%d" (
        echo  Deleting %%d...
        rmdir /s /q "%%d" 2>nul
    )
)

REM Remove .pyc files
del /s /q *.pyc 2>nul

echo.
echo ✅ Cleanup complete!
echo.
echo 📊 Status:
echo  ✓ venv/ deleted
echo  ✓ frames/ deleted
echo  ✓ models/ deleted
echo  ✓ output/ deleted
echo  ✓ Python cache cleaned
echo.
echo 📦 Ready to zip!
echo.
echo Next steps:
echo  1. Right-click this folder
echo  2. Send to → Compressed (zipped) folder
echo  3. Name it: video-ai-dataset.zip
echo  4. Share or move to another PC
echo.
echo On new PC:
echo  1. Extract the zip
echo  2. Run: SETUP.bat
echo  3. Done!
echo.

pause
