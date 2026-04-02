@echo off
REM Create Windows Shortcut for Video AI Dataset Generator

setlocal enabledelayedexpansion

set "TARGET=%~dp0RUN_APP.bat"
set "SHORTCUT=%USERPROFILE%\Desktop\Video AI Dataset Generator.lnk"
set "ICON=%~dp0flask_app\templates\index.html"

echo Creating shortcut...

REM Use PowerShell to create the shortcut (more reliable)
powershell -NoProfile -Command ^
  "$ws = New-Object -ComObject WScript.Shell; " ^
  "$s = $ws.CreateShortcut('%SHORTCUT%'); " ^
  "$s.TargetPath = '%TARGET%'; " ^
  "$s.WorkingDirectory = '%~dp0'; " ^
  "$s.Description = 'Video AI Dataset Generator'; " ^
  "$s.IconLocation = 'C:\Windows\System32\imageres.dll,99'; " ^
  "$s.Save()"

if exist "%SHORTCUT%" (
    echo ✓ Shortcut created: %SHORTCUT%
    echo.
    echo You can now run the app by double-clicking the shortcut on your desktop!
) else (
    echo Failed to create shortcut
)

pause
