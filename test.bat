@echo off
title Golden One - Automated Tests
cd /d %~dp0
set PYTHONPATH=%cd%
echo ===================================================
echo   Running Golden One Automated Test Suite...
echo ===================================================
python test_runner.py
pause
