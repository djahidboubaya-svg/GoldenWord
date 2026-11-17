@echo off
chcp 65001 >nul
title Agent IA Prospection - GOLDEN WORD
cd /d %~dp0

set PYTHONIOENCODING=utf-8

echo ===============================================================================
echo   AGENT IA AUTONOME DE PROSPECTION EDUCATIVE - GOLDEN WORD
echo   Plateforme Interactive pour les Etablissements en Algerie
echo ===============================================================================
echo.

:: 1. Verifier l'environnement virtuel
echo [1/4] Verification de l'environnement Python...
if exist ".venv\Scripts\python.exe" goto :VENV_READY

:: Rechercher Python sur le systeme
set "SYS_PY="
python --version >nul 2>&1
if not errorlevel 1 set "SYS_PY=python" & goto :CREATE_VENV

py --version >nul 2>&1
if not errorlevel 1 set "SYS_PY=py" & goto :CREATE_VENV

if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    set "SYS_PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    goto :CREATE_VENV
)

if exist "C:\Python314\python.exe" (
    set "SYS_PY=C:\Python314\python.exe"
    goto :CREATE_VENV
)

echo.
echo [ERREUR] Python 3 est introuvable sur cette machine.
echo Veuillez installer Python depuis https://www.python.org/downloads/
echo.
pause
exit /b 1

:CREATE_VENV
echo [2/4] Creation de l'environnement virtuel local...
"%SYS_PY%" -m venv .venv
if errorlevel 1 (
    echo [ERREUR] Echec de creation du dossier .venv.
    pause
    exit /b 1
)

:VENV_READY
set "PY_EXE=.venv\Scripts\python.exe"
echo [OK] Environnement Python operationnel (.venv).

:: 2. Dependances (rapide si deja installees)
if exist ".venv\Lib\site-packages\openpyxl" goto :DEPS_OK
echo.
echo [2/4] Installation des modules requis...
"%PY_EXE%" -m pip install -r requirements.txt
:DEPS_OK
echo [OK] Modules et dependances prets.

:: 3. Fichier .env
if not exist ".env" (
    if exist ".env.example" copy .env.example .env >nul
)

:: 4. Base de donnees
echo.
echo [3/4] Verification de la base de donnees SQLite...
"%PY_EXE%" -c "from database import init_db; init_db()"
echo [OK] Base de donnees connectee (58 wilayas d'Algerie).

:: 5. Demarrage du serveur
echo.
echo ===============================================================================
echo [4/4] DEMARRAGE DE L'APPLICATION WEB : http://127.0.0.1:8000
echo ===============================================================================
echo.
echo   Lien officiel obligatoire integre :
echo   https://goldenword.onrender.com/presentation#why
echo.
echo   Le navigateur s'ouvre automatiquement dans 2 secondes.
echo   L'application reste active en arriere-plan meme si vous fermez le navigateur.
echo   Pour arreter le serveur, fermez simplement cette fenetre.
echo ===============================================================================
echo.

"%PY_EXE%" main.py

echo.
echo Le serveur s'est arrete.
pause
