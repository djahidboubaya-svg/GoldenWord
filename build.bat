pyinstaller backend/app.py ^
  --noconsole ^
  --onefile ^
  --name game-tv-show ^
  --add-data "backend/static;backend/static" ^
  --add-data "backend/instance;backend/instance" ^
  --add-data "backend/templates;backend/templates" ^
  --add-data "backend/frontend;backend/frontend"
pause
