@echo off
REM Script de déploiement GNS3 - Mode glisser-déposer (Windows)
REM Usage: Glisser le dossier du projet GNS3 sur ce fichier .bat

if "%~1"=="" (
    echo.
    echo [Erreur] Veuillez glisser le dossier du projet GNS3 sur ce fichier !
    echo.
    echo Utilisation:
    echo   1. Trouvez votre dossier de projet GNS3
    echo   2. Glissez le dossier sur deploy_dragdrop.bat
    echo   3. Relachez la souris, le script s'executera automatiquement
    echo.
    pause
    exit /b 1
)

set "SCRIPT_DIR=%~dp0"
set "TARGET_DIR=%~1"

echo.
echo ============================================
echo Outil de deploiement GNS3 - Mode glisser-deposer
echo ============================================
echo.
echo Dossier du projet cible: %TARGET_DIR%
echo.

cd /d "%SCRIPT_DIR%"

python deploy_dragdrop.py "%TARGET_DIR%"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo Deploiement termine !
    echo ============================================
) else (
    echo.
    echo ============================================
    echo Echec du deploiement ! Veuillez verifier les erreurs.
    echo ============================================
)

echo.
pause
