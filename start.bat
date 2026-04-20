@echo off
chcp 65001 >nul 2>&1

echo.
echo ==============================================
echo   Behavioral Experiment Tool - Starting
echo   xingwei shiyan shuju caiji gongju
echo ==============================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.9+
    echo         Download: https://www.python.org/downloads/
    echo         IMPORTANT: Check "Add Python to PATH" during install
    pause
    exit /b 1
)

echo [1/3] Python found:
python --version

echo [2/3] Installing dependencies...
cd /d "%~dp0"
pip install -r requirements.txt -q
if %errorlevel% neq 0 (
    echo [WARN] pip install failed, trying with mirror...
    pip install -r requirements.txt -q -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo [3/3] Starting server...
echo.
echo ==============================================
echo   Server starting...
echo   URL: http://localhost:5000
echo   Close this window to stop the server
echo ==============================================
echo.

python backend\app.py

pause
