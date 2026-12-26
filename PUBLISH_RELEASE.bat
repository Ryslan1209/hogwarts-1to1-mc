@echo off
chcp 65001 >nul
title Hogwarts 1:1 — Публикация релиза на GitHub
cd /d "%~dp0"

set /p VER="Введите версию релиза (например v1.0.1): "
set /p NOTES="Описание изменений: "
set /p SKIP="Пропустить загрузку сторонних модов (Y/N, быстрее): "

if /I "%SKIP%"=="Y" (
    python "%~dp0Hogwarts_1_20_1\tools\publish_release.py" --version "%VER%" --notes "%NOTES%" --skip-thirdparty
) else (
    python "%~dp0Hogwarts_1_20_1\tools\publish_release.py" --version "%VER%" --notes "%NOTES%"
)
pause
