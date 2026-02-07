@echo off
REM Script d'installation Conda pour Windows (dev avec SQLite, sans Redis)

echo 🚀 Installation de JobHunter (dev) avec Conda sur Windows...

REM Vérification de Conda
conda --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Conda n'est pas installé. Veuillez installer Miniconda ou Anaconda.
    echo 📥 Téléchargez depuis: https://docs.conda.io/en/latest/miniconda.html
    pause
    exit /b 1
)

echo ✅ Conda détecté

REM Nettoyage de l'environnement existant s'il existe
echo 🧹 Nettoyage de l'environnement existant...
conda env remove -n jobhunter-dev -y 2>nul

REM Création de l'environnement de dev (SQLite)
echo 🔨 Création de l'environnement jobhunter-dev...
conda env create -f environment-dev.yml

if errorlevel 1 (
    echo ❌ Erreur lors de la création de l'environnement
    echo 💡 Essayez de mettre à jour conda: conda update conda
    pause
    exit /b 1
)

echo ✅ Environnement créé avec succès

REM Activation de l'environnement
echo 🔄 Activation de l'environnement...
call conda activate jobhunter-dev

REM Vérification de l'installation
echo 🧪 Vérification de l'installation...
python --version
pip list | findstr fastapi

echo ✅ Installation dev terminée!
echo.
echo 🚀 Pour démarrer l'application:
echo    conda activate jobhunter-dev
echo    python -m uvicorn app.api.main:app --reload

echo 📚 En dev Windows: SQLite utilisé, pas de Redis/PostgreSQL requis

pause