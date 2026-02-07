# JobHunter - Version de Développement

Cette version de développement utilise SQLite au lieu de PostgreSQL et Redis, ce qui simplifie grandement l'installation et le démarrage.

## 🚀 Démarrage rapide

### Option 1: Avec conda (recommandé)

1. **Créer l'environnement conda de développement :**
   ```bash
   scripts\setup-dev-conda.bat
   ```

2. **Démarrer l'application :**
   ```bash
   scripts\start-dev-conda.bat
   ```

### Option 2: Avec pip/venv

1. **Créer l'environnement virtuel :**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

2. **Installer les dépendances :**
   ```bash
   pip install -r requirements-dev.txt
   ```

3. **Configurer l'environnement :**
   ```bash
   copy env.dev .env
   ```

4. **Démarrer l'application :**
   ```bash
   scripts\start-dev.bat
   ```

## 📁 Structure des fichiers

- `environment-dev.yml` - Environnement conda pour le développement
- `requirements-dev.txt` - Dépendances pip pour le développement
- `env.dev` - Configuration d'environnement pour le développement
- `scripts/setup-dev-conda.bat` - Script de configuration conda
- `scripts/start-dev-conda.bat` - Script de démarrage conda
- `scripts/start-dev.bat` - Script de démarrage pip/venv

## 🔧 Configuration

La version de développement utilise :
- **Base de données :** SQLite (fichier `data/jobhunter_dev.db`)
- **Cache :** Pas de Redis (fonctionnalités désactivées)
- **Tâches :** Pas de Celery (traitement synchrone)
- **Workers :** 1 seul worker pour simplifier le debug

## 🌐 Accès

Une fois démarrée, l'application est disponible sur :
- **API :** http://localhost:8000
- **Documentation :** http://localhost:8000/docs
- **Base de données :** Fichier SQLite dans `data/jobhunter_dev.db`

## 🐛 Debug

- Les logs sont plus détaillés (niveau DEBUG)
- Pas de Redis/Celery = moins de complexité
- Base de données SQLite = facile à inspecter avec un outil comme DB Browser

## 📝 Notes

- Cette version est optimisée pour le développement local
- Les fonctionnalités avancées (Celery, Redis) sont désactivées
- Parfait pour tester les scrapers et l'API sans infrastructure complexe