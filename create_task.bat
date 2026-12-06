@echo off
echo ========================================================
echo Creation de la tache planifiee pour MHS Scraper
echo ========================================================

REM Obtenir le chemin du dossier courant
set "PROJECT_DIR=%~dp0"
set "PYTHON_EXE=%PROJECT_DIR%venv\Scripts\python.exe"
set "SCRIPT_PATH=%PROJECT_DIR%auto_scraper.py"

REM Vérifier si l'environnement virtuel existe
if not exist "%PYTHON_EXE%" (
    echo [ERREUR] L'environnement virtuel n'a pas ete trouve dans le dossier venv.
    echo Veuillez vous assurer que le script est dans le bon dossier.
    pause
    exit /b
)

echo.
echo Chemin Python : %PYTHON_EXE%
echo Chemin Script : %SCRIPT_PATH%
echo.

REM Créer la tâche planifiée sous Windows
REM /sc HOURLY = Exécuter toutes les heures
REM /mo 1 = 1 fois par heure
REM La tâche appellera python.exe auto_scraper.py
schtasks /create /tn "MHS_Veille_Scraper" /tr "\"%PYTHON_EXE%\" \"%SCRIPT_PATH%\"" /sc hourly /mo 1 /f

echo.
if %errorlevel% equ 0 (
    echo [SUCCES] La tache planifiee "MHS_Veille_Scraper" a ete creee !
    echo Elle s'executera toutes les heures pour verifier le fichier mhs_config.json.
) else (
    echo [ERREUR] Impossible de creer la tache planifiee.
    echo Assurez-vous d'executer ce fichier (.bat) en tant qu'Administrateur.
)
echo.
pause
