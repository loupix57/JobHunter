#!/bin/bash

# Script de build Docker pour JobHunter sur x86_64
# Pour développement sur PC/Mac

set -e

echo "🚀 Construction de l'image Docker JobHunter pour x86_64..."

# Variables
IMAGE_NAME="jobhunter"
TAG="latest"
PLATFORM="linux/amd64"
DOCKERFILE="Dockerfile.x86_64"

# Vérification de Docker
if ! which docker > /dev/null 2>&1; then
    echo "❌ Docker n'est pas installé"
    exit 1
fi

# Nettoyage des images précédentes (optionnel)
echo "🧹 Nettoyer les images Docker précédentes ? (y/N): "
read REPLY
if [ "$REPLY" = "y" ] || [ "$REPLY" = "Y" ]; then
    echo "🧹 Nettoyage des images précédentes..."
    docker system prune -f
    docker image prune -f
fi

# Build de l'image
echo "🔨 Construction de l'image $IMAGE_NAME:$TAG..."
echo "📱 Plateforme cible: $PLATFORM"

# Build avec cache multi-stage
docker build \
    --platform $PLATFORM \
    --tag $IMAGE_NAME:$TAG \
    --tag $IMAGE_NAME:latest \
    --build-arg BUILDKIT_INLINE_CACHE=1 \
    -f $DOCKERFILE \
    .

# Vérification de la taille de l'image
echo "📊 Taille de l'image:"
docker images $IMAGE_NAME:$TAG --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"

# Test de l'image
echo "🧪 Test de l'image..."
docker run --rm $IMAGE_NAME:$TAG python --version

echo "✅ Build terminé avec succès!"
echo "🐳 Pour démarrer l'application:"
echo "   docker-compose up -d"
echo ""
echo "🔍 Pour voir les logs:"
echo "   docker-compose logs -f app"
echo ""
echo "🛑 Pour arrêter:"
echo "   docker-compose down"