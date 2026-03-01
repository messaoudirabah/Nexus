@echo off
title NEXUS - BUILD FRONTEND
echo ========================================
echo   NEXUS FINANCE PRO - FRONTEND BUILDER
echo ========================================
echo.
cd frontend

echo [1/4] Cleaning old build...
if exist dist rd /s /q dist

echo.
echo [2/4] Installing Node dependencies...
call npm install

echo.
echo [3/4] Building production bundle...
call npm run build

echo.
if exist dist (
    echo SUCCESS: Frontend build complete!
    echo.
    echo [4/4] You can now run 'python launcher.py' for Standalone Mode.
) else (
    echo FAILED: Build did not create 'dist' folder. check errors above.
)
echo.
pause
