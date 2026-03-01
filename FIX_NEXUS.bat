@echo off
title NEXUS FIXER & LAUNCHER
echo ========================================
echo   NEXUS FINANCE PRO - EMERGENCY FIXER
echo ========================================
echo.

echo [1/4] Checking Python packages...
python -m pip install fastapi uvicorn requests pydantic pywebview

echo.
echo [2/4] Cleaning up old processes...
echo Closing any previous Nexus processes on port 8010...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8010') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8005') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000') do taskkill /f /pid %%a >nul 2>&1

echo.
echo [3/4] Checking Database...
if not exist finances.db (
    echo Database missing! Creating empty db...
    type nul > finances.db
)

echo.
echo [3/4] STARTING SERVICES...
echo.
echo TIP: If you haven't built the frontend yet, 
echo      run 'BUILD_FRONTEND.bat' first to avoid "127.0.0.1 refused" errors.
echo.
echo Starting Backend...
python backend/main.py

echo.
echo [4/4] If backend failed, check backend_debug.log
pause
