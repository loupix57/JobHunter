@echo off
REM Script de build Docker pour JobHunter sur Windows
REM Optimisé pour Raspberry Pi 3B+

echo 🚀 Construction de l'image Docker JobHunter...

REM Variables
set IMAGE_NAME=jobhunter
set TAG=latest
set PLATFORM=linux/arm64

REM Vérification de Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker n'est pas installé
    pause
    exit /b 1
)

REM Nettoyage des images précédentes (optionnel)
set /p CLEANUP="🧹 Nettoyer les images Docker précédentes ? (y/N): "
if /i "%CLEANUP%"=="y" (
    echo 🧹 Nettoyage des images précédentes...
    docker system prune -f
    docker image prune -f
)

REM Build de l'image
echo 🔨 Construction de l'image %IMAGE_NAME%:%TAG%...
echo 📱 Plateforme cible: %PLATFORM%

REM Build avec cache multi-stage
docker build ^
    --platform %PLATFORM% ^
    --tag %IMAGE_NAME%:%TAG% ^
    --tag %IMAGE_NAME%:latest ^
    --build-arg BUILDKIT_INLINE_CACHE=1 ^
    .

REM Vérification de la taille de l'image
echo 📊 Taille de l'image:
docker images %IMAGE_NAME%:%TAG% --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"

REM Test de l'image
echo 🧪 Test de l'image...
docker run --rm %IMAGE_NAME%:%TAG% python --version

echo ✅ Build terminé avec succès!
echo 🐳 Pour démarrer l'application:
echo    docker-compose up -d
echo.
echo 🔍 Pour voir les logs:
echo    docker-compose logs -f app
echo.
echo 🛑 Pour arrêter:
echo    docker-compose down

pause