#!/bin/bash

# Script de démarrage pour JobHunter
# Optimisé pour Raspberry Pi

set -e

echo "🚀 Démarrage de JobHunter..."

# Vérifier que l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "❌ Environnement virtuel non trouvé. Exécutez d'abord l'installation."
    exit 1
fi

# Activer l'environnement virtuel
source venv/bin/activate

# Vérifier que le fichier .env existe
if [ ! -f ".env" ]; then
    echo "❌ Fichier .env non trouvé. Copiez env.example vers .env et configurez-le."
    exit 1
fi

# Créer les dossiers de logs s'ils n'existent pas
mkdir -p logs

# Vérifier que PostgreSQL est démarré
if ! pg_isready -q; then
    echo "❌ PostgreSQL n'est pas démarré. Démarrez-le avec: sudo systemctl start postgresql"
    exit 1
fi

# Vérifier que Redis est démarré
if ! redis-cli ping > /dev/null 2>&1; then
    echo "❌ Redis n'est pas démarré. Démarrez-le avec: sudo systemctl start redis-server"
    exit 1
fi

# Créer les tables si elles n'existent pas
echo "📊 Initialisation de la base de données..."
python -c "from app.core.database import create_tables; create_tables()"

# Démarrer l'API
echo "🌐 Démarrage de l'API sur le port 8000..."
python -m app.api.main &

# Attendre un peu pour que l'API démarre
sleep 3

# Vérifier que l'API répond
if curl -s http://localhost:8000/api/v1/health > /dev/null; then
    echo "✅ API démarrée avec succès!"
    echo "📖 Documentation disponible sur: http://localhost:8000/docs"
    echo "🔍 API disponible sur: http://localhost:8000/api/v1"
else
    echo "❌ L'API n'a pas démarré correctement"
    exit 1
fi

echo "🎯 JobHunter est prêt!"
echo "💡 Pour arrêter l'API, utilisez Ctrl+C"