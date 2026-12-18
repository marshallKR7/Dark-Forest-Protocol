@echo off
rem DARK FOREST PROTOCOL launcher for Windows.
rem Prefer the Python launcher (py), fall back to python on PATH.
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (set "PY=py -3") else (set "PY=python")

if not exist "build\harness.jar" (
    %PY% tools\build_harness.py
    if errorlevel 1 (
        echo.
        echo Could not build the Java harness. Install a JDK ^(javac + java^) and a
        echo Python 3.11+ interpreter, make sure both are on your PATH, then retry.
        exit /b 1
    )
)

%PY% server\app.py %*
