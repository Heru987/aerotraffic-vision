@echo off
title Install Dependensi AeroTraffic-Vision
echo ========================================================
echo   Memasang Seluruh Dependensi Python...
echo ========================================================
cd /d "%~dp0"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo.
echo ========================================================
echo   Instalasi Selesai! Sekarang Anda bisa menjalankan:
echo   JALANKAN_DASHBOARD.bat
echo ========================================================
pause
