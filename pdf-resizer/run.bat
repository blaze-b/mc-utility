@echo off
REM PDF Resizer Runner Script for Windows
REM This script runs the Python PDF resizer with proper environment setup

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Error: Python is not installed or not in PATH
    echo   Please install Python 3 to use this script
    exit /b 1
)

REM Check if pypdf is installed
python -c "import pypdf" >nul 2>&1 || python -c "import PyPDF2" >nul 2>&1
if errorlevel 1 (
    echo ⚠ Warning: pypdf or PyPDF2 is not installed
    echo   Installing pypdf...
    pip install pypdf
    if errorlevel 1 (
        echo ✗ Error: Failed to install pypdf
        echo   Please run: pip install pypdf
        exit /b 1
    )
)

REM Run the Python script with all arguments passed through
python "%SCRIPT_DIR%pdf-resizer.py" %*

