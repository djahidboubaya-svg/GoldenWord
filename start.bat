@echo off
title Golden One - Game TV Show
cd /d %~dp0
set PYTHONPATH=%cd%
echo ===================================================
echo   Starting Golden One Educational TV Show...
echo ===================================================
python run.py
pause
