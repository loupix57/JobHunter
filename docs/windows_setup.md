# Installation JobHunter sur Windows

## Prérequis

### Python 3.9+
- Télécharger depuis [python.org](https://www.python.org/downloads/)
- Cocher "Add Python to PATH" lors de l'installation
- Vérifier l'installation : `python --version`

### Optionnel : PostgreSQL
- Télécharger depuis [postgresql.org](https://www.postgresql.org/download/windows/)
- Ou utiliser SQLite pour le développement

### Optionnel : Redis
- Télécharger depuis [GitHub](https://github.com/microsoftarchive/redis/releases)
- Ou utiliser le mode sans Redis pour le développement

## Installation

### Option 1: Avec Conda (recommandé)

#### 1. Installer Miniconda
- Télécharger depuis [conda.io](https://docs.conda.io/en/latest/miniconda.html)
- Installer avec les options par défaut
- Redémarrer le terminal

#### 2. Installation automatique
```cmd
# Cloner le projet
git clone <repository_url>
cd jobhunter

# Installation complète
scripts\conda_install_windows.bat
```

#### 3. Démarrage
```cmd
# Démarrer l'application
scripts\conda_start_windows.bat
```

### Option 2: Avec venv (Python standard)

#### 1. Installation automatique
```cmd
# Cloner le projet
git clone <repository_url>
cd jobhunter

# Installation complète
scripts\install_windows.bat
```

#### 2. Démarrage
```cmd
# Démarrer l'application
scripts\start_windows.bat
```

## Configuration

### Fichier .env
```env
# Base de données (SQLite pour le développement)
DATABASE_URL=sqlite:///./jobhunter.db
DATABASE_URL_ASYNC=sqlite+aiosqlite:///./jobhunter.db

# Redis (optionnel)
REDIS_URL=redis://localhost:6379/0

# API
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=1
DEBUG=true

# Scraping
SCRAPING_DELAY_MIN=1
SCRAPING_DELAY_MAX=3
SCRAPING_CONCURRENT_REQUESTS=1
SCRAPING_RETRY_TIMES=3
SCRAPING_TIMEOUT=30

# Windows optimizations
RPI_MODE=false
LOW_MEMORY_MODE=false
MAX_WORKERS=1
```

## Utilisation

### Démarrage manuel
```cmd
# Activer l'environnement
conda activate jobhunter
# ou
venv\Scripts\activate.bat

# Démarrer l'API
python -m app.api.main
```

### API disponible
- **API** : http://localhost:8000/api/v1
- **Documentation** : http://localhost:8000/docs
- **Santé** : http://localhost:8000/api/v1/health

## Développement

### Structure du projet
```
jobhunter/
├── app/                    # Code principal
├── scripts/               # Scripts Windows
├── docs/                  # Documentation
├── logs/                  # Fichiers de logs
└── tests/                 # Tests unitaires
```

### Commandes utiles

#### Avec Conda
```cmd
# Activer l'environnement
conda activate jobhunter

# Désactiver l'environnement
conda deactivate

# Mettre à jour l'environnement
conda env update -f environment.yml

# Supprimer l'environnement
conda env remove -n jobhunter
```

#### Avec venv
```cmd
# Activer l'environnement
venv\Scripts\activate.bat

# Désactiver l'environnement
deactivate

# Supprimer l'environnement
rmdir /s venv
```

## Dépannage

### Problèmes courants

1. **Python non trouvé**
   - Vérifier que Python est dans le PATH
   - Redémarrer le terminal après installation

2. **Conda non trouvé**
   - Redémarrer le terminal après installation
   - Vérifier l'installation : `conda --version`

3. **Erreur de permissions**
   - Exécuter en tant qu'administrateur
   - Vérifier les antivirus

4. **Port 8000 occupé**
   - Changer le port dans .env
   - Ou arrêter le processus qui utilise le port

### Logs
```cmd
# Voir les logs
type logs\jobhunter.log

# Logs en temps réel
type logs\jobhunter.log | findstr /C:"ERROR"
```

## Optimisations Windows

### Performance
- Utiliser SSD pour de meilleures performances
- Désactiver l'antivirus en temps réel pour le développement
- Augmenter la mémoire virtuelle si nécessaire

### Sécurité
- Configurer le pare-feu Windows
- Utiliser des variables d'environnement pour les secrets
- Ne pas commiter le fichier .env

## Déploiement

### Services Windows
```cmd
# Créer un service Windows (optionnel)
sc create "JobHunter API" binPath="C:\path\to\jobhunter\scripts\start_windows.bat"
sc start "JobHunter API"
```

### Docker (optionnel)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "app.api.main"]
```

## Support

### Ressources
- [Documentation Python](https://docs.python.org/)
- [Documentation FastAPI](https://fastapi.tiangolo.com/)
- [Documentation Conda](https://docs.conda.io/)

### Aide
- Vérifier les logs dans `logs/`
- Utiliser le mode debug : `DEBUG=true`
- Tester l'API : `curl http://localhost:8000/api/v1/health`