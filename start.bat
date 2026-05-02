@echo off
echo Student Performance Predictor - Quick Start
echo ==========================================

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.10+ and try again
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt

echo Starting application...
python app.py

pause
