@echo off
REM Script de démarrage pour JobHunter sur Windows (dev - SQLite, sans Redis)

echo 🚀 Démarrage de JobHunter (dev) sur Windows...

REM Vérifier que conda est installé
conda --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Conda n'est pas installé.
    echo 📥 Installez Miniconda: https://docs.conda.io/en/latest/miniconda.html
    pause
    exit /b 1
)

REM Activer l'environnement conda de dev
echo ⚡ Activation de l'environnement conda jobhunter-dev...
call conda activate jobhunter-dev
if errorlevel 1 (
    echo ❌ Impossible d'activer l'environnement jobhunter-dev
    echo 💡 Installez-le: scripts\install-conda.bat
    pause
    exit /b 1
)

REM Vérifier que le fichier .env existe
if not exist ".env" (
    echo ⚠️  .env non trouvé - utilisation des valeurs par défaut (SQLite)
) else (
    echo 📄 .env détecté
)

REM Créer les dossiers de logs s'ils n'existent pas
if not exist "logs" mkdir logs

REM Initialiser la base (SQLite via SQLAlchemy)
echo 📊 Initialisation de la base (SQLite)...
python -c "from app.core.database import create_tables; create_tables()"
if errorlevel 1 (
    echo ⚠️  Initialisation SQLite: vérifiez la config
)

REM Démarrer l'API
echo 🌐 Démarrage de l'API sur le port 8000...
start "JobHunter API (dev)" python -m uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload

REM Attendre un peu pour que l'API démarre
timeout /t 3 /nobreak >nul

REM Vérifier que l'API répond
curl -s http://localhost:8000/api/v1/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ API démarrée avec succès!
    echo 📖 Docs: http://localhost:8000/docs
) else (
    echo ❌ L'API n'a pas démarré correctement
)

echo 🎯 JobHunter (dev) est prêt!
echo 💡 Pour stopper, fermez la fenêtre de l'API

echo 💡 Pour désactiver l'environnement: conda deactivate

pause