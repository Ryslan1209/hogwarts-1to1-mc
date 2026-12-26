@echo off
chcp 65001 >nul
title Hogwarts 1:1 — Mini-Launcher
cd /d "%~dp0"

where pythonw >nul 2>nul
if %ERRORLEVEL%==0 (
    start "" pythonw "%~dp0Hogwarts_1_20_1\tools\hogwarts_launcher_gui.py"
    exit /b 0
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python "%~dp0Hogwarts_1_20_1\tools\hogwarts_launcher_gui.py"
    if %ERRORLEVEL% neq 0 pause
    exit /b %ERRORLEVEL%
)

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 "%~dp0Hogwarts_1_20_1\tools\hogwarts_launcher_gui.py"
    if %ERRORLEVEL% neq 0 pause
    exit /b %ERRORLEVEL%
)

echo [ОШИБКА] Python 3 не найден на этом ПК!
echo Установите Python 3.10+ с https://www.python.org/downloads/ (отметьте "Add Python to PATH").
start "" https://www.python.org/downloads/
pause
exit /b 1
