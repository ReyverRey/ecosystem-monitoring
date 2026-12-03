@echo off
rem Launch the air quality dashboard: starts Streamlit and opens the browser.
setlocal
cd /d "%~dp0"
where pythonw >nul 2>&1
if errorlevel 1 (
    echo Python not found in PATH. Install Python and try again.
    pause
    exit /b 1
)
start "" pythonw "%~dp0launch.py"
exit /b 0
