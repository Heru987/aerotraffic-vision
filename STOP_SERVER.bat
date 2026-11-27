@echo off
echo Menghentikan Server Streamlit...
taskkill /F /IM streamlit.exe >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8501 ^| findstr LISTENING') do taskkill /F /PID %%a >nul 2>&1
echo Server berhasil dimatikan.
pause
