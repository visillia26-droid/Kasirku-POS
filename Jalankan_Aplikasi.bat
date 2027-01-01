@echo off
title Kasirku POS - Sistem Kasir UMKM
cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel%==0 (
    python main.py
    goto end
)

where py >nul 2>nul
if %errorlevel%==0 (
    py main.py
    goto end
)

echo [ERROR] Python tidak ditemukan di komputer ini.
echo Silakan unduh dan install Python 3 dari https://www.python.org/downloads/
pause

:end
