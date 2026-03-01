@echo off
echo ========================================
echo   FORCE KILL & REBUILD NEXUS 🛠️
echo   (Pour fixer l'erreur de modification)
echo ========================================
echo.

echo [1/4] Killing ZOMBIE processes... 🧟
taskkill /F /IM "Nexus Finance Pro.exe" 2>nul
taskkill /F /IM nexus.exe 2>nul
taskkill /F /IM python.exe 2>nul
taskkill /F /IM uvicorn.exe 2>nul

echo.
echo [2/4] Waiting for release of port 8010...
timeout /t 3 /nobreak >nul

echo.
echo [3/4] Cleaning caches...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist backend\__pycache__ rmdir /s /q backend\__pycache__
if exist frontend\.vite rmdir /s /q frontend\.vite
if exist frontend\dist rmdir /s /q frontend\dist

echo.
echo [4/4] Starting CLEAN Build...
call BUILD_STABLE_RELEASE.bat

echo.
echo ========================================
echo   DONE! Le bouton Modifier devrait marcher.
echo   Lancez: releases/Nexus_Finance_Pro_Setup.exe
echo ========================================
pause
