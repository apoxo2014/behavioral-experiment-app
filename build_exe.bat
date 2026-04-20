@echo off
chcp 65001 >nul 2>&1

echo.
echo ==============================================
echo   Behavioral Experiment Tool - Build EXE
echo ==============================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.9+
    pause
    exit /b 1
)

echo [1/4] Python found:
python --version

echo [2/4] Installing build dependencies...
pip install pyinstaller -q
pip install -r requirements.txt -q

echo [3/4] Checking frontend build...
if not exist "static\index.html" (
    echo [ERROR] Frontend not built! static\index.html not found.
    pause
    exit /b 1
)

echo [4/4] Building EXE (may take 2-5 minutes)...
cd /d "%~dp0"
python build.py

echo.
echo Build complete! Check dist\behavioral_experiment\ folder.
pause
