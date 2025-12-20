@echo off
title YouTube Automation Launcher
cls

:: ---------------------------------------------------------
:: 1. CHECK FOR PYTHON
:: ---------------------------------------------------------
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed on this computer!
    echo.
    echo Please install Python from https://www.python.org/downloads/
    echo IMPORTANT: Check the box "Add Python to PATH" during install.
    echo.
    pause
    exit
)

:: ---------------------------------------------------------
:: 2. AUTO-SETUP (First Time Only)
:: ---------------------------------------------------------
if not exist "venv" (
    echo [NEW INSTALL DETECTED] Setting up the bot for you...
    echo ---------------------------------------------------
    
    :: Create the hidden environment
    echo 1/3 Creating virtual environment...
    python -m venv venv
    
    :: Activate it
    call venv\Scripts\activate
    
    :: Install dependencies (Fixes the distutils error too)
    echo 2/3 Installing libraries...
    pip install -r requirements.txt
    
    echo 3/3 Setup Complete!
    echo ---------------------------------------------------
    timeout /t 2 >nul
)

:: ---------------------------------------------------------
:: 3. LAUNCH THE BOT
:: ---------------------------------------------------------
echo Launching Application...
call venv\Scripts\activate
python app.py

:: If it crashes, keep window open to see why
if %errorlevel% neq 0 (
    echo.
    echo [CRASH DETECTED] The bot crashed. See the error above.
    pause
)