#!/bin/bash

# Script de nettoyage et réinstallation Conda pour Linux/Mac
# Résout les problèmes de fichiers corrompus

set -e

echo "🧹 Nettoyage de l'environnement Conda JobHunter..."

# Vérification de Conda
if ! which conda > /dev/null 2>&1; then
    echo "❌ Conda n'est pas installé"
    exit 1
fi

echo "✅ Conda détecté"

# Suppression complète de l'environnement existant
echo "🗑️ Suppression de l'environnement existant..."
conda env remove -n jobhunter-dev -y 2>/dev/null || true
conda env remove -n jobhunter -y 2>/dev/null || true

# Nettoyage du cache conda
echo "🧹 Nettoyage du cache conda..."
conda clean --all -y

# Nettoyage du cache pip
echo "🧹 Nettoyage du cache pip..."
pip cache purge 2>/dev/null || true

# Mise à jour de conda
echo "🔄 Mise à jour de conda..."
conda update conda -y

echo "✅ Nettoyage terminé!"
echo ""
echo "🚀 Pour réinstaller l'environnement:"
echo "   conda env create -f environment-windows.yml"
echo ""
echo "📚 Ou utilise le script d'installation:"
echo "   ./scripts/install-conda.sh"