# Architecture du système JobHunter

## Vue d'ensemble

JobHunter est un système de scrapping intelligent d'offres d'emploi et d'intérim, optimisé pour fonctionner sur un Raspberry Pi 3B+ avec Python 3.9.

## Architecture générale

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   API REST      │    │   Scrapers      │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   (Python)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Base de       │
                       │   données       │
                       │   (PostgreSQL)  │
                       └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Redis         │
                       │   (Celery)      │
                       └─────────────────┘
```

## Composants principaux

### 1. API REST (FastAPI)

- **Port**: 8000
- **Workers**: 2 (optimisé pour RPi)
- **Documentation**: `/docs` (en mode debug)

#### Endpoints principaux

- `GET /api/v1/jobs` - Liste des offres d'emploi
- `GET /api/v1/jobs/{id}` - Détail d'une offre
- `POST /api/v1/scraping/start` - Démarre le scraping
- `GET /api/v1/scraping/status/{task_id}` - Statut du scraping
- `GET /api/v1/monitoring/metrics` - Métriques système

### 2. Système de scraping

#### Scrapers implémentés

- **Indeed** (`indeed.py`)
- **HelloWork** (`hellowork.py`)
- **LinkedIn** (`linkedin.py`)
- **France Travail** (`france_travail.py`)
- **Actual** (`actual.py`)

#### Fonctionnalités

- Gestion des proxies et rotation
- Rate limiting adaptatif
- Retry automatique
- Délais aléatoires
- Rotation des User-Agents

### 3. Base de données (PostgreSQL)

#### Tables principales

- `job_offers` - Offres d'emploi
- `companies` - Entreprises
- `job_applications` - Candidatures
- `scraping_sessions` - Sessions de scraping

#### Optimisations RPi

- Pool de connexions limité
- Index optimisés
- Compression des données brutes

### 4. Système de tâches (Celery + Redis)

#### Queues

- `scraping` - Tâches de scraping
- `cleanup` - Nettoyage des données
- `notification` - Notifications

#### Tâches programmées

- Scraping quotidien à 6h
- Scraping intérim à 8h
- Nettoyage quotidien à 2h
- Déduplication à 3h

### 5. Services métier

#### Déduplication

- Algorithme de similarité fuzzy
- Comparaison titre/entreprise/localisation
- Fusion automatique des offres

#### Nettoyage des données

- Validation des offres
- Suppression des données obsolètes
- Score de qualité des données

## Optimisations Raspberry Pi

### Configuration système

```python
# Mode RPi activé automatiquement
RPI_MODE = True
LOW_MEMORY_MODE = True
MAX_WORKERS = 2
SCRAPING_CONCURRENT_REQUESTS = 2
```

### Gestion mémoire

- Pool de connexions limité
- Rotation des logs (10MB max)
- Compression des données brutes
- Nettoyage automatique

### Performance

- Workers Celery limités
- Délais de scraping adaptés
- Timeout réduits
- Monitoring des ressources

## Sécurité

### Rate limiting

- Délais aléatoires entre requêtes
- Rotation des proxies
- User-Agents variables

### Gestion des erreurs

- Retry automatique
- Logging détaillé
- Monitoring des alertes

## Monitoring

### Métriques système

- CPU, mémoire, disque
- Alertes automatiques
- Logs structurés

### Métriques métier

- Nombre d'offres scrapées
- Taux de déduplication
- Qualité des données

## Déploiement

### Prérequis

- Python 3.9+
- PostgreSQL 12+
- Redis 6+
- 2GB RAM minimum

### Installation

```bash
pip install -r requirements.txt
cp env.example .env
# Configuration de la DB et Redis
python -m alembic upgrade head
```

### Démarrage

```bash
# API
uvicorn app.api.main:app --host 0.0.0.0 --port 8000

# Workers Celery
celery -A app.tasks.celery_app worker --loglevel=info

# Planificateur
celery -A app.tasks.celery_app beat --loglevel=info
```

## Évolutivité

### Ajout de nouveaux scrapers

1. Créer une classe héritant de `BaseScraper`
2. Implémenter `scrape_jobs()` et `_parse_job_offer()`
3. Ajouter au `ScrapingManager`

### Configuration

- Variables d'environnement
- Configuration centralisée
- Mode debug/production

## Maintenance

### Nettoyage automatique

- Suppression des offres inactives (>30 jours)
- Nettoyage des sessions (>7 jours)
- Compression des données brutes

### Monitoring

- Alertes système
- Métriques de performance
- Logs centralisés