@echo off
REM Script de démarrage Docker pour JobHunter sur Windows
REM Démarre tous les services avec docker-compose

echo 🚀 Démarrage de JobHunter avec Docker...

REM Vérification de Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker n'est pas installé
    pause
    exit /b 1
)

REM Vérification de docker-compose
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ docker-compose n'est pas installé
    pause
    exit /b 1
)

REM Vérification que les fichiers nécessaires existent
if not exist "Dockerfile" (
    echo ❌ Dockerfile non trouvé
    pause
    exit /b 1
)

if not exist "docker-compose.yml" (
    echo ❌ docker-compose.yml non trouvé
    pause
    exit /b 1
)

REM Build de l'image si nécessaire
echo 🔨 Vérification de l'image Docker...
docker images jobhunter:latest >nul 2>&1
if errorlevel 1 (
    echo 📦 Build de l'image Docker...
    call scripts\docker-build.bat
)

REM Démarrage des services
echo 🐳 Démarrage des services...
docker-compose up -d

REM Attente que les services soient prêts
echo ⏳ Attente du démarrage des services...
timeout /t 10 /nobreak >nul

REM Vérification de l'état des services
echo 🔍 Vérification de l'état des services...
docker-compose ps

REM Test de l'API
echo 🧪 Test de l'API...
curl -f http://localhost:8000/api/v1/health >nul 2>&1
if errorlevel 1 (
    echo ⚠️  API non accessible, vérifiez les logs:
    echo    docker-compose logs app
) else (
    echo ✅ API accessible sur http://localhost:8000
    echo 📚 Documentation disponible sur http://localhost:8000/docs
)

echo ✅ JobHunter démarré avec succès!
echo.
echo 🔍 Commandes utiles:
echo    docker-compose logs -f app          # Voir les logs de l'API
echo    docker-compose logs -f celery-worker # Voir les logs du worker
echo    docker-compose ps                    # Voir l'état des services
echo    docker-compose down                  # Arrêter tous les services

pause