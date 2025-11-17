#!/bin/bash
# PROMME Git Initialization Script for Linux/Mac
# This script helps initialize Git repository for PROMME project

echo "========================================"
echo "PROMME Git Repository Setup"
echo "========================================"
echo ""

# Check if .gitignore exists
if [ ! -f .gitignore ]; then
    echo "ERROR: .gitignore file not found!"
    echo "Please make sure .gitignore exists in the project root."
    exit 1
fi

echo "[1/4] Checking Git installation..."
if ! command -v git &> /dev/null; then
    echo "ERROR: Git is not installed or not in PATH"
    echo "Please install Git: https://git-scm.com/"
    exit 1
fi
echo "OK: Git is installed"
echo ""

echo "[2/4] Initializing Git repository..."
if [ -d .git ]; then
    echo "WARNING: .git directory already exists"
    echo "Repository is already initialized."
else
    git init
    echo "OK: Git repository initialized"
fi
echo ""

echo "[3/4] Checking for sensitive files..."
if [ -f "креды.txt" ]; then
    echo "WARNING: креды.txt found - checking if ignored..."
    if git check-ignore "креды.txt" > /dev/null 2>&1; then
        echo "OK: креды.txt is properly ignored"
    else
        echo "ERROR: креды.txt is NOT ignored! Please check .gitignore"
    fi
fi

if [ -f "config/.env" ]; then
    echo "WARNING: config/.env found - checking if ignored..."
    if git check-ignore "config/.env" > /dev/null 2>&1; then
        echo "OK: config/.env is properly ignored"
    else
        echo "ERROR: config/.env is NOT ignored! Please check .gitignore"
    fi
fi
echo ""

echo "[4/4] Ready to commit!"
echo ""
echo "Next steps:"
echo "1. Review files to be committed: git status"
echo "2. Add files: git add ."
echo "3. Commit: git commit -m 'Initial commit'"
echo ""
echo "IMPORTANT: Make sure .env and креды.txt are NOT in the commit!"
echo ""

