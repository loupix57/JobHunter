#!/bin/bash

# Script d'installation pour JobHunter
# Optimisé pour Raspberry Pi

set -e

echo "🛠️ Installation de JobHunter..."

# Vérifier que Python 3.9+ est installé
python_version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.9+ requis. Version actuelle: $python_version"
    echo "💡 Installez Python 3.9 avec: sudo apt install python3.9 python3.9-venv python3.9-dev"
    exit 1
fi

echo "✅ Python $python_version détecté"

# Mettre à jour le système
echo "📦 Mise à jour du système..."
sudo apt update

# Installer les dépendances système
echo "🔧 Installation des dépendances système..."
sudo apt install -y python3.9 python3.9-venv python3.9-dev build-essential libpq-dev
sudo apt install -y postgresql postgresql-contrib redis-server
sudo apt install -y curl git

# Démarrer les services
echo "🚀 Démarrage des services..."
sudo systemctl start postgresql
sudo systemctl start redis-server
sudo systemctl enable postgresql
sudo systemctl enable redis-server

# Créer l'environnement virtuel
echo "🐍 Création de l'environnement virtuel..."
python3.9 -m venv venv
source venv/bin/activate

# Mettre à jour pip
echo "📦 Mise à jour de pip..."
pip install --upgrade pip

# Installer les dépendances Python
echo "📚 Installation des dépendances Python..."
pip install -r requirements.txt

# Configuration de PostgreSQL
echo "🗄️ Configuration de PostgreSQL..."
sudo -u postgres psql -c "CREATE DATABASE jobhunter;" || echo "Base de données jobhunter existe déjà"
sudo -u postgres psql -c "CREATE USER jobhunter WITH PASSWORD 'jobhunter123';" || echo "Utilisateur jobhunter existe déjà"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE jobhunter TO jobhunter;"

# Configuration de l'application
echo "⚙️ Configuration de l'application..."
if [ ! -f ".env" ]; then
    cp env.example .env
    echo "📝 Fichier .env créé. Éditez-le avec vos paramètres."
fi

# Créer les dossiers nécessaires
echo "📁 Création des dossiers..."
mkdir -p logs
mkdir -p data

# Rendre les scripts exécutables
chmod +x scripts/*.sh

# Test de l'installation
echo "🧪 Test de l'installation..."
source venv/bin/activate
python -c "from app.core.database import create_tables; create_tables()"
echo "✅ Base de données initialisée"

# Test de l'API
echo "🌐 Test de l'API..."
timeout 10s python -m app.api.main &
API_PID=$!
sleep 5

if curl -s http://localhost:8000/api/v1/health > /dev/null; then
    echo "✅ API fonctionne correctement"
    kill $API_PID 2>/dev/null || true
else
    echo "❌ L'API ne répond pas"
    kill $API_PID 2>/dev/null || true
    exit 1
fi

echo ""
echo "🎉 Installation terminée avec succès!"
echo ""
echo "📋 Prochaines étapes:"
echo "1. Éditez le fichier .env avec vos paramètres"
echo "2. Démarrez l'application avec: ./scripts/start.sh"
echo "3. Accédez à la documentation: http://localhost:8000/docs"
echo ""
echo "💡 Pour un déploiement en production, consultez docs/installation.md"