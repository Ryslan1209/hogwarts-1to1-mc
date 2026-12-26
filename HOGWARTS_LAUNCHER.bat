@echo off
chcp 65001 >nul
title Hogwarts 1:1 — Mini-Launcher
cd /d "%~dp0"

set "PS_SCRIPT=%~dp0Hogwarts_1_20_1\tools\hogwarts_launcher.ps1"
if not exist "%PS_SCRIPT%" (
    echo [ОШИБКА] Не найден файл "%PS_SCRIPT%"!
    echo Сначала полностью распакуйте ZIP-архив в обычную папку ^(ПКМ - Извлечь все^), не запускайте прямо из архива.
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -STA -File "%PS_SCRIPT%"
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ОШИБКА] Лаунчер завершился с кодом %ERRORLEVEL%.
    if exist "%~dp0Hogwarts_1_20_1\launcher_error.log" (
        echo Подробности в Hogwarts_1_20_1\launcher_error.log:
        type "%~dp0Hogwarts_1_20_1\launcher_error.log"
    )
    pause
    exit /b %ERRORLEVEL%
)
