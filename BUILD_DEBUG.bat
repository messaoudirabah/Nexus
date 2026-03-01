@echo off
echo ========================================
echo   Nexus Finance Pro V3 BUILDER 🛠️
echo ========================================

echo [1/4] Cleaning old caches...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo.
echo [2/4] Checking requirements...
pip install pyinstaller requests fastapi uvicorn pydantic pywebview Pillow

echo.
echo [2.5/4] Preparing Branded Icon...
python convert_icon.py

echo.
echo [3/4] Building Frontend...
cd frontend
call npm run build
cd ..

echo.
echo [4/4] Bundling DEBUG EXE (Console Enabled)...
pyinstaller --clean nexus_debug.spec

echo.
echo ========================================
echo   BUILD V3 COMPLETE! 
echo.
echo   1. Allez dans 'dist/Nexus_DEBUG'
echo   2. Envoyez 'Nexus_DEBUG.exe' sur l'autre PC
echo   3. VERIFIEZ SI VOUS VOYEZ "V3" EN ROUGE
echo ========================================
pause
