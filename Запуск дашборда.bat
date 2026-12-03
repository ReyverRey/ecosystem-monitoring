@echo off
rem Launch the air quality dashboard: find Python, start Streamlit, open the browser.
setlocal enabledelayedexpansion
cd /d "%~dp0"
set "PYW="

rem 1) bundled Hermes Python (has Streamlit installed)
for /d %%D in ("%LOCALAPPDATA%\hermes\tools\python-*") do if exist "%%~fD\pythonw.exe" set "PYW=%%~fD\pythonw.exe"

rem 2) Hermes virtual environments
if not defined PYW for /d %%D in ("%LOCALAPPDATA%\hermes\installs\*") do if exist "%%~fD\venv\Scripts\pythonw.exe" set "PYW=%%~fD\venv\Scripts\pythonw.exe"

rem 3) regular Python installations
if not defined PYW for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do if exist "%%~fD\pythonw.exe" set "PYW=%%~fD\pythonw.exe"
if not defined PYW for /d %%D in ("C:\Python*") do if exist "%%~fD\pythonw.exe" set "PYW=%%~fD\pythonw.exe"

rem 4) PATH
if not defined PYW for %%P in (pythonw.exe) do set "PYW=%%~$PATH:P"

if not defined PYW (
    echo Python not found. Install Python and try again.
    pause
    exit /b 1
)

start "" "%PYW%" "%~dp0launch.py"
exit /b 0
