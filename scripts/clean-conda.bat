@echo off
REM Script de nettoyage et réinstallation Conda pour Windows
REM Résout les problèmes de fichiers corrompus

echo 🧹 Nettoyage de l'environnement Conda JobHunter...

REM Vérification de Conda
conda --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Conda n'est pas installé
    pause
    exit /b 1
)

echo ✅ Conda détecté

REM Suppression complète de l'environnement existant
echo 🗑️ Suppression de l'environnement existant...
conda env remove -n jobhunter-dev -y 2>nul
conda env remove -n jobhunter -y 2>nul

REM Nettoyage du cache conda
echo 🧹 Nettoyage du cache conda...
conda clean --all -y

REM Nettoyage du cache pip
echo 🧹 Nettoyage du cache pip...
pip cache purge 2>nul

REM Mise à jour de conda
echo 🔄 Mise à jour de conda...
conda update conda -y

echo ✅ Nettoyage terminé!
echo.
echo 🚀 Pour réinstaller l'environnement:
echo    conda env create -f environment-windows.yml
echo.
echo 📚 Ou utilise le script d'installation:
echo    scripts\install-conda.bat

pause