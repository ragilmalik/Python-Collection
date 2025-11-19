@echo off
REM One-Click GitHub to Excel Runner for Windows
REM This script sets up everything and runs the collection

echo ==================================================
echo   GitHub Repository Collector - ONE CLICK RUN
echo ==================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python found
python --version
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet

if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo Dependencies installed successfully
echo.

echo ==================================================
echo   Starting Collection...
echo ==================================================
echo.

REM Check if GITHUB_TOKEN is set
if "%GITHUB_TOKEN%"=="" (
    echo WARNING: GITHUB_TOKEN environment variable not set.
    echo Rate limit: 60 requests/hour ^(very slow!^)
    echo.
    echo To increase to 5000 requests/hour:
    echo 1. Create a token at: https://github.com/settings/tokens
    echo 2. Run: set GITHUB_TOKEN=your_token_here
    echo 3. Run this script again
    echo.
    set /p continue="Continue anyway? (y/n): "
    if /i not "%continue%"=="y" exit /b 1
) else (
    echo GitHub token detected - Rate limit: 5000 requests/hour
)

echo.

REM Run the collector
python github_to_excel.py

if %errorlevel% equ 0 (
    echo.
    echo ==================================================
    echo   SUCCESS! Your Excel file is ready!
    echo ==================================================
    echo.

    REM Find the most recent Excel file
    for /f "delims=" %%i in ('dir /b /o-d *.xlsx 2^>nul') do (
        set EXCEL_FILE=%%i
        goto :found
    )

    :found
    if defined EXCEL_FILE (
        echo File: %EXCEL_FILE%
        echo.
        echo Opening file in Excel...
        start "" "%EXCEL_FILE%"
    )
) else (
    echo.
    echo ERROR: Collection failed. Check the error messages above.
    pause
    exit /b 1
)

pause
