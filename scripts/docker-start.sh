#!/bin/bash

# Script de démarrage Docker pour JobHunter
# Démarre tous les services avec docker-compose

set -e

echo "🚀 Démarrage de JobHunter avec Docker..."

# Vérification de Docker
if ! which docker > /dev/null 2>&1; then
    echo "❌ Docker n'est pas installé"
    exit 1
fi

# Vérification de docker-compose
if ! which docker-compose > /dev/null 2>&1; then
    echo "❌ docker-compose n'est pas installé"
    exit 1
fi

# Vérification que les fichiers nécessaires existent
if [ ! -f "Dockerfile" ]; then
    echo "❌ Dockerfile non trouvé"
    exit 1
fi

if [ ! -f "docker-compose.yml" ]; then
    echo "❌ docker-compose.yml non trouvé"
    exit 1
fi

# Build de l'image si nécessaire
echo "🔨 Vérification de l'image Docker..."
if ! docker images jobhunter:latest > /dev/null 2>&1; then
    echo "📦 Build de l'image Docker..."
    ./scripts/docker-build.sh
fi

# Démarrage des services
echo "🐳 Démarrage des services..."
docker-compose up -d

# Attente que les services soient prêts
echo "⏳ Attente du démarrage des services..."
sleep 10

# Vérification de l'état des services
echo "🔍 Vérification de l'état des services..."
docker-compose ps

# Test de l'API
echo "🧪 Test de l'API..."
if curl -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "✅ API accessible sur http://localhost:8000"
    echo "📚 Documentation disponible sur http://localhost:8000/docs"
else
    echo "⚠️  API non accessible, vérifiez les logs:"
    echo "   docker-compose logs app"
fi

echo "✅ JobHunter démarré avec succès!"
echo ""
echo "🔍 Commandes utiles:"
echo "   docker-compose logs -f app          # Voir les logs de l'API"
echo "   docker-compose logs -f celery-worker # Voir les logs du worker"
echo "   docker-compose ps                    # Voir l'état des services"
echo "   docker-compose down                  # Arrêter tous les services"