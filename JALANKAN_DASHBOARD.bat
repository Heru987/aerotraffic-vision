@echo off
title AeroTraffic-Vision Server
echo ========================================================
echo   Menyalakan AeroTraffic-Vision Dashboard Server...
echo   Mode Portabel: Berjalan di laptop mana saja
echo ========================================================

:: Pindah ke folder tempat file bat ini berada secara otomatis
cd /d "%~dp0"

:: Jalankan streamlit langsung tanpa hardcode path
python -m streamlit run app_dashboard.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Gagal menjalankan Streamlit!
    echo Pastikan Python dan dependensi sudah terpasang dengan perintah:
    echo pip install -r requirements.txt
    echo.
)
pause
