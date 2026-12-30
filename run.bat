@echo off
setlocal EnableExtensions EnableDelayedExpansion
title Cyberbullying Detection System

:: ========================================================
:: Cyberbullying Detection System Launcher
:: ========================================================

:: 1. Dynamic project base paths (not hardcoded)
set "BASE_DIR=%~dp0"
if "%BASE_DIR:~-1%"=="\" set "BASE_DIR=%BASE_DIR:~0,-1%"
cd /d "%BASE_DIR%"

set "VENV_DIR=%BASE_DIR%\venv"
set "REQUIREMENTS_FILE=%BASE_DIR%\requirements.txt"
set "APP_FILE=%BASE_DIR%\app.py"

:: 2. Configurable Host and Port (CLI args or env vars, defaults to 127.0.0.1:5000)
:: Usage: run.bat [PORT]  OR  run.bat [HOST] [PORT]
if not "%~2"=="" (
    set "HOST=%~1"
    set "PORT=%~2"
) else if not "%~1"=="" (
    echo %~1| findstr /r "^[0-9][0-9]*$" >nul
    if not errorlevel 1 (
        set "PORT=%~1"
    ) else (
        set "HOST=%~1"
    )
)
if "%HOST%"=="" set "HOST=127.0.0.1"
if "%PORT%"=="" set "PORT=5000"

:: Browser URL (if binding to 0.0.0.0, browser opens 127.0.0.1)
set "BROWSER_HOST=%HOST%"
if "%BROWSER_HOST%"=="0.0.0.0" set "BROWSER_HOST=127.0.0.1"
set "APP_URL=http://%BROWSER_HOST%:%PORT%"

echo ========================================================
echo        Cyberbullying Detection System
echo ========================================================
echo [INFO] Directory : %BASE_DIR%
echo [INFO] Server    : %HOST%:%PORT%
echo [INFO] URL       : %APP_URL%
echo ========================================================
echo.

:: -----------------------------------------------------------
:: Step 1: Check existing virtual environment
:: -----------------------------------------------------------
if exist "%VENV_DIR%\Scripts\python.exe" (
    "%VENV_DIR%\Scripts\python.exe" -c "import sys" >nul 2>&1
    if not errorlevel 1 (
        echo [INFO] Valid virtual environment found.
        set "PYTHON_EXE=%VENV_DIR%\Scripts\python.exe"
        goto :CHECK_DEPENDENCIES
    ) else (
        echo [WARN] Existing virtual environment is invalid or points to another path.
    )
)

:: -----------------------------------------------------------
:: Step 2: Locate System Python
:: -----------------------------------------------------------
echo [INFO] Detecting system Python...
set "SYSTEM_PYTHON="

:: 2a. Check python in PATH (skipping WindowsApps placeholder)
python -c "import sys; print(sys.executable)" >nul 2>&1
if not errorlevel 1 (
    for /f "delims=" %%p in ('python -c "import sys; print(sys.executable)"') do (
        echo "%%p" | findstr /i "WindowsApps" >nul
        if errorlevel 1 set "SYSTEM_PYTHON=%%p"
    )
)

:: 2b. Check py launcher
if not defined SYSTEM_PYTHON (
    py -3 -c "import sys; print(sys.executable)" >nul 2>&1
    if not errorlevel 1 (
        for /f "delims=" %%p in ('py -3 -c "import sys; print(sys.executable)"') do (
            set "SYSTEM_PYTHON=%%p"
        )
    )
)

:: 2c. Check standard LocalAppData paths
if not defined SYSTEM_PYTHON (
    for %%V in (313 312 311 310 39) do (
        if not defined SYSTEM_PYTHON (
            if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" (
                "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" -c "import sys" >nul 2>&1
                if not errorlevel 1 (
                    set "SYSTEM_PYTHON=%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe"
                    set "PATH=%LOCALAPPDATA%\Programs\Python\Python%%V;%LOCALAPPDATA%\Programs\Python\Python%%V\Scripts;!PATH!"
                )
            )
        )
    )
)

:: 2d. Check standard ProgramFiles paths
if not defined SYSTEM_PYTHON (
    for %%V in (313 312 311 310 39) do (
        if not defined SYSTEM_PYTHON (
            if exist "%ProgramFiles%\Python%%V\python.exe" (
                "%ProgramFiles%\Python%%V\python.exe" -c "import sys" >nul 2>&1
                if not errorlevel 1 (
                    set "SYSTEM_PYTHON=%ProgramFiles%\Python%%V\python.exe"
                    set "PATH=%ProgramFiles%\Python%%V;%ProgramFiles%\Python%%V\Scripts;!PATH!"
                )
            )
        )
    )
)

if defined SYSTEM_PYTHON (
    echo [INFO] Found Python at: "!SYSTEM_PYTHON!"
    goto :SETUP_ENVIRONMENT
)

:: -----------------------------------------------------------
:: Step 3: Python not available - Download, Install and Set Env
:: -----------------------------------------------------------
echo.
echo [WARN] Python was not found on your system.
echo [INFO] Downloading Python 3.11 automatically...

set "PY_VERSION=3.11.9"
set "INSTALLER_NAME=python-%PY_VERSION%-amd64.exe"
if not "%PROCESSOR_ARCHITECTURE%"=="AMD64" if not "%PROCESSOR_ARCHITEW6432%"=="AMD64" (
    set "INSTALLER_NAME=python-%PY_VERSION%.exe"
)
set "PY_URL=https://www.python.org/ftp/python/%PY_VERSION%/%INSTALLER_NAME%"
set "INSTALLER_PATH=%TEMP%\%INSTALLER_NAME%"

echo [INFO] Downloading installer from %PY_URL%...
where curl >nul 2>&1
if not errorlevel 1 (
    curl.exe -L -k -o "%INSTALLER_PATH%" "%PY_URL%"
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (New-Object System.Net.WebClient).DownloadFile('%PY_URL%', '%INSTALLER_PATH%')"
)

if not exist "%INSTALLER_PATH%" (
    echo.
    echo [ERROR] Failed to download Python installer automatically.
    echo Please install Python manually from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [INFO] Installing Python %PY_VERSION% silently (per-user, no admin required)...
start /wait "" "%INSTALLER_PATH%" /quiet InstallAllUsers=0 PrependPath=1 Include_test=0 Include_pip=1 SimpleInstall=1
del "%INSTALLER_PATH%" >nul 2>&1

:: Update PATH environment variable
set "PATH=%LOCALAPPDATA%\Programs\Python\Python311;%LOCALAPPDATA%\Programs\Python\Python311\Scripts;!PATH!"

if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "SYSTEM_PYTHON=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    echo [INFO] Python installed and environment configured.
) else (
    where python >nul 2>&1
    if not errorlevel 1 (
        for /f "delims=" %%p in ('python -c "import sys; print(sys.executable)"') do set "SYSTEM_PYTHON=%%p"
    ) else (
        echo.
        echo [ERROR] Python installation finished but python executable could not be detected.
        echo Please restart your terminal or install Python from https://www.python.org/
        pause
        exit /b 1
    )
)

:: -----------------------------------------------------------
:: Step 4: Setup Virtual Environment ("set env")
:: -----------------------------------------------------------
:SETUP_ENVIRONMENT
echo.
echo [INFO] Setting up virtual environment at "%VENV_DIR%"...
if exist "%VENV_DIR%" (
    echo [INFO] Recreating existing virtual environment...
    "!SYSTEM_PYTHON!" -m venv --clear "%VENV_DIR%"
) else (
    "!SYSTEM_PYTHON!" -m venv "%VENV_DIR%"
)

if not exist "%VENV_DIR%\Scripts\python.exe" (
    echo [WARN] Could not create virtual environment. Falling back to system Python.
    set "PYTHON_EXE=!SYSTEM_PYTHON!"
) else (
    set "PYTHON_EXE=%VENV_DIR%\Scripts\python.exe"
    echo [INFO] Virtual environment created successfully.
)

:: -----------------------------------------------------------
:: Step 5: Check and Install Dependencies
:: -----------------------------------------------------------
:CHECK_DEPENDENCIES
echo.
echo [INFO] Checking Python package dependencies...
"%PYTHON_EXE%" -c "import flask, joblib, sklearn, nltk" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing required packages from "%REQUIREMENTS_FILE%"...
    "%PYTHON_EXE%" -m pip install --upgrade pip
    "%PYTHON_EXE%" -m pip install -r "%REQUIREMENTS_FILE%"
    if errorlevel 1 (
        echo.
        echo [ERROR] Failed to install required packages.
        pause
        exit /b 1
    )
) else (
    echo [INFO] All dependencies are satisfied.
)

:: Download NLTK stopwords if missing
"%PYTHON_EXE%" -c "import nltk; nltk.download('stopwords', quiet=True)" >nul 2>&1

:: -----------------------------------------------------------
:: Step 6: Launch Web App and Start Server
:: -----------------------------------------------------------
echo.
echo [INFO] Opening browser at %APP_URL%...
start "" "%APP_URL%"

echo [INFO] Starting Flask server on %HOST%:%PORT%...
echo.
echo ========================================================
echo Application is running at %APP_URL%
echo Press Ctrl+C or close this window to stop the server.
echo ========================================================
echo.

:: Export host and port to environment for app.py
set "HOST=%HOST%"
set "PORT=%PORT%"

"%PYTHON_EXE%" "%APP_FILE%"

echo.
echo Application stopped.
pause
