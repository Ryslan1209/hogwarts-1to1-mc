@echo off
chcp 65001 >nul
title Hogwarts 1:1 — Forge 1.20.1
cd /d "%~dp0"

set "PS_SCRIPT=%~dp0tools\hogwarts_launcher.ps1"
if not exist "%PS_SCRIPT%" (
    echo [ОШИБКА] Не найден "%PS_SCRIPT%"!
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -STA -File "%PS_SCRIPT%" -PlayNow
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ОШИБКА] Minecraft не запустился (код %ERRORLEVEL%).
    if exist "%~dp0artifacts\launch\client_stderr.log" type "%~dp0artifacts\launch\client_stderr.log"
    if exist "%~dp0launcher_error.log" type "%~dp0launcher_error.log"
    pause
    exit /b %ERRORLEVEL%
)
