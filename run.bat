@echo off
title STJIT NAVI - Flask Application
echo ========================================================
echo   Starting STJIT NAVI (Flask Application)
echo ========================================================
echo.
echo Opening browser at http://127.0.0.1:5000 ...
start "" "http://127.0.0.1:5000"
echo.
cd /d "%~dp0"
python app.py
pause
