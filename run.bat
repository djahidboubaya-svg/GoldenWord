@echo off
title Game Server
cd /d %~dp0
set PYTHONPATH=%cd%
python -m backend.app
pause