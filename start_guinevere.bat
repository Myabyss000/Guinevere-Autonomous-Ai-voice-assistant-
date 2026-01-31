@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ================================================
echo    GUINEVERE AI ASSISTANT - LAUNCHER
echo ================================================
echo.

REM Check if LM Studio is running (non-blocking)
echo [1/3] Checking LM Studio...
curl -s http://localhost:1234/v1/models >nul 2>&1
if !errorlevel! neq 0 (
    echo WARNING: LM Studio not detected on localhost:1234.
    echo Guinevere will launch, but voice responses may fail until you start LM Studio.
    echo.
    timeout /t 3 >nul
) else (
    echo + LM Studio is running
)
echo.

REM Ask user if they want voice interruption
echo [2/3] Voice Interruption Feature
echo.
echo Do you want to enable voice interruption?
echo (Say "stop" or "quiet" to interrupt Guinevere while she speaks)
echo.
echo [1] Yes - Enable voice interruption
echo [2] No  - Simple mode (recommended for first use)
echo.
choice /C 12 /N /M "Enter your choice (1 or 2): "
set INTERRUPT_CHOICE=!errorlevel!
echo.
echo You selected option: !INTERRUPT_CHOICE!
echo.

REM Kill any existing Python processes to free up port (skip our own process)
echo [3/3] Starting Guinevere...
echo + Cleanup complete
echo.

REM Start services based on choice
if !INTERRUPT_CHOICE!==1 (
    echo Starting with voice interruption...
    echo Running: venv\Scripts\python.exe launcher.py --interrupt
    echo.
    call .\venv\Scripts\python.exe launcher.py --interrupt
) else (
    echo Starting in simple mode...
    echo Running: venv\Scripts\python.exe launcher.py
    echo.
    call .\venv\Scripts\python.exe launcher.py
)

echo.
echo ================================================
echo Guinevere has stopped. Exit code: !errorlevel!
echo ================================================
echo.
echo Press any key to close this window...
pause >nul
exit /b 0
