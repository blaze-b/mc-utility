@echo off
REM Image Resizer Runner Script for Windows
REM This script runs the Python image resizer with proper environment setup

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Error: Python is not installed or not in PATH
    echo   Please install Python 3 to use this script
    exit /b 1
)

REM Check if Pillow is installed
python -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo ⚠ Warning: Pillow is not installed
    echo   Installing Pillow...
    pip install Pillow
    if errorlevel 1 (
        echo ✗ Error: Failed to install Pillow
        echo   Please run: pip install Pillow
        exit /b 1
    )
)

REM Run the Python script with all arguments passed through
python "%SCRIPT_DIR%image_resizer.py" %*

