@echo off
REM PROMME Git Initialization Script for Windows
REM This script helps initialize Git repository for PROMME project

echo ========================================
echo PROMME Git Repository Setup
echo ========================================
echo.

REM Check if .gitignore exists
if not exist .gitignore (
    echo ERROR: .gitignore file not found!
    echo Please make sure .gitignore exists in the project root.
    pause
    exit /b 1
)

echo [1/4] Checking Git installation...
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git is not installed or not in PATH
    echo Please install Git from https://git-scm.com/
    pause
    exit /b 1
)
echo OK: Git is installed
echo.

echo [2/4] Initializing Git repository...
if exist .git (
    echo WARNING: .git directory already exists
    echo Repository is already initialized.
) else (
    git init
    echo OK: Git repository initialized
)
echo.

echo [3/4] Checking for sensitive files...
git status --porcelain >nul 2>&1
if exist креды.txt (
    echo WARNING: креды.txt found - checking if ignored...
    git check-ignore креды.txt >nul 2>&1
    if errorlevel 1 (
        echo ERROR: креды.txt is NOT ignored! Please check .gitignore
    ) else (
        echo OK: креды.txt is properly ignored
    )
)
if exist config\.env (
    echo WARNING: config\.env found - checking if ignored...
    git check-ignore config\.env >nul 2>&1
    if errorlevel 1 (
        echo ERROR: config\.env is NOT ignored! Please check .gitignore
    ) else (
        echo OK: config\.env is properly ignored
    )
)
echo.

echo [4/4] Ready to commit!
echo.
echo Next steps:
echo 1. Review files to be committed: git status
echo 2. Add files: git add .
echo 3. Commit: git commit -m "Initial commit"
echo.
echo IMPORTANT: Make sure .env and креды.txt are NOT in the commit!
echo.

pause

