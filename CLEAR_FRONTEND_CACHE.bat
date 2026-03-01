@echo off
echo ========================================
echo   NEXUS FRONTEND CACHE CLEANER 🧹
echo ========================================

echo [1/4] Stopping any running dev servers...
taskkill /F /IM node.exe 2>nul

echo.
echo [2/4] Removing old build artifacts...
cd frontend
if exist dist rmdir /s /q dist
if exist node_modules\.vite rmdir /s /q node_modules\.vite
if exist .vite rmdir /s /q .vite

echo.
echo [3/4] Rebuilding frontend...
call npm run build

echo.
echo [4/4] Verification...
if exist dist (
    echo ✅ Frontend rebuilt successfully!
    echo.
    echo Next step: Run BUILD_STABLE_RELEASE.bat or BUILD_DEBUG.bat
) else (
    echo ❌ Build failed. Check for errors above.
)

cd ..
pause
