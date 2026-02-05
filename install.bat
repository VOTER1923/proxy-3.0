@echo off
REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH.
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo Installing dependencies from requirements.txt...
python -m pip install -r requirements.txt

echo.
echo Installing individual modules:
echo - cryptography
echo - python-dotenv
echo - psutil
echo - matplotlib
echo - Flask
echo.

if %errorlevel% equ 0 (
    echo.
    echo Dependencies installed successfully!
    echo.
    echo All modules installed:
    echo   - cryptography (encryption)
    echo   - python-dotenv (environment variables)
    echo   - psutil (system monitoring)
    echo   - matplotlib (monitoring charts)
    echo   - Flask (web framework)
) else (
    echo.
    echo Failed to install dependencies. Check the errors above.
    pause
    exit /b 1
)

pause
