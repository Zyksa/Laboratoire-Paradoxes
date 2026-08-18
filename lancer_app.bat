@echo off
title Laboratoire des Paradoxes Mathematiques
echo ======================================================================
echo   Lancement du Laboratoire des Paradoxes Mathematiques & Probabilistes
echo ======================================================================
echo.

:: Tester si python standard fonctionne
python --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    start "" python "%~dp0main.py"
    exit /b 0
)

:: Tester le lanceur py
py --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    start "" py -3 "%~dp0main.py"
    exit /b 0
)

:: Tester python3
python3 --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    start "" python3 "%~dp0main.py"
    exit /b 0
)

:: Tester l'installation locale python3.11
if exist "%USERPROFILE%\.local\bin\python3.11.exe" (
    start "" "%USERPROFILE%\.local\bin\python3.11.exe" "%~dp0main.py"
    exit /b 0
)

echo [ERREUR] Aucun executable Python trouve sur votre systeme.
echo Veuillez verifier que Python 3 est installe et dans le PATH.
pause
