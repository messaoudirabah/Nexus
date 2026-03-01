@echo off
echo ========================================
echo   Nexus Finance Pro FINAL RELEASE 🚀
echo ========================================

echo [1/5] Cleaning old caches...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist release rmdir /s /q release
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo.
echo [2/5] Checking requirements...
pip install pyinstaller requests fastapi uvicorn pydantic pywebview Pillow

echo.
echo [2.5/5] Preparing Branded Icon...
python convert_icon.py

echo.
echo [3/5] Building Frontend...
cd frontend
call npm install
call npm run build
cd ..

echo.
echo [4/5] Bundling Stable EXE (Windowed Mode)...
pyinstaller --clean nexus.spec

echo.
echo [5/5] Creating Windows Installer (Inno Setup)...
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" setup_config.iss
) else (
    echo [WARNING] Inno Setup compiler (ISCC.exe) not found.
    echo Make sure Inno Setup 6 is installed.
)

echo.
echo ========================================
echo   FINAL RELEASE READY! 🏆
echo.
echo   Localisation: release\Nexus_Finance_Pro_Setup.exe
echo   Partagez ce fichier pour toute installation.
echo ========================================
pause
