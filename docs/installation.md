# Guide d'installation JobHunter

## Prérequis

### Système

- **OS**: Raspberry Pi OS (64-bit recommandé)
- **Python**: 3.9 ou supérieur
- **RAM**: 2GB minimum (4GB recommandé)
- **Stockage**: 8GB minimum (16GB recommandé)

### Services externes

- **PostgreSQL**: 12 ou supérieur
- **Redis**: 6 ou supérieur

## Installation sur Raspberry Pi

### 1. Mise à jour du système

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3.9 python3.9-venv python3.9-dev
sudo apt install -y postgresql postgresql-contrib redis-server
sudo apt install -y build-essential libpq-dev
```

### 2. Configuration de PostgreSQL

```bash
# Connexion en tant que postgres
sudo -u postgres psql

# Création de la base de données et de l'utilisateur
CREATE DATABASE jobhunter;
CREATE USER jobhunter WITH PASSWORD 'votre_mot_de_passe';
GRANT ALL PRIVILEGES ON DATABASE jobhunter TO jobhunter;
\q
```

### 3. Configuration de Redis

```bash
# Redis est déjà installé, vérifiez qu'il fonctionne
sudo systemctl status redis-server
sudo systemctl enable redis-server
```

### 4. Installation de l'application

```bash
# Cloner le repository
git clone <repository_url>
cd jobhunter

# Créer l'environnement virtuel
python3.9 -m venv venv
source venv/bin/activate

# Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configuration

```bash
# Copier le fichier de configuration
cp env.example .env

# Éditer la configuration
nano .env
```

Configuration minimale dans `.env`:

```env
# Database
DATABASE_URL=postgresql://jobhunter:password@localhost:5432/jobhunter
DATABASE_URL_ASYNC=postgresql+asyncpg://jobhunter:password@localhost:5432/jobhunter

# Redis
REDIS_URL=redis://localhost:6379/0

# API
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=2
DEBUG=false

# Raspberry Pi optimizations
RPI_MODE=true
LOW_MEMORY_MODE=true
MAX_WORKERS=2
```

### 6. Initialisation de la base de données

```bash
# Créer les tables
python -c "from app.core.database import create_tables; create_tables()"

# Ou avec Alembic (recommandé)
pip install alembic
alembic upgrade head
```

### 7. Test de l'installation

```bash
# Tester l'API
python -m app.api.main

# Dans un autre terminal
curl http://localhost:8000/api/v1/health
```

## Déploiement en production

### 1. Service systemd pour l'API

Créer `/etc/systemd/system/jobhunter-api.service`:

```ini
[Unit]
Description=JobHunter API
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/jobhunter
Environment=PATH=/home/pi/jobhunter/venv/bin
ExecStart=/home/pi/jobhunter/venv/bin/uvicorn app.api.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 2. Service systemd pour Celery Worker

Créer `/etc/systemd/system/jobhunter-worker.service`:

```ini
[Unit]
Description=JobHunter Celery Worker
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/jobhunter
Environment=PATH=/home/pi/jobhunter/venv/bin
ExecStart=/home/pi/jobhunter/venv/bin/celery -A app.tasks.celery_app worker --loglevel=info
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 3. Service systemd pour Celery Beat

Créer `/etc/systemd/system/jobhunter-beat.service`:

```ini
[Unit]
Description=JobHunter Celery Beat
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/jobhunter
Environment=PATH=/home/pi/jobhunter/venv/bin
ExecStart=/home/pi/jobhunter/venv/bin/celery -A app.tasks.celery_app beat --loglevel=info
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 4. Activation des services

```bash
# Recharger systemd
sudo systemctl daemon-reload

# Activer les services
sudo systemctl enable jobhunter-api
sudo systemctl enable jobhunter-worker
sudo systemctl enable jobhunter-beat

# Démarrer les services
sudo systemctl start jobhunter-api
sudo systemctl start jobhunter-worker
sudo systemctl start jobhunter-beat

# Vérifier le statut
sudo systemctl status jobhunter-api
sudo systemctl status jobhunter-worker
sudo systemctl status jobhunter-beat
```

## Configuration avancée

### 1. Optimisations PostgreSQL

Éditer `/etc/postgresql/12/main/postgresql.conf`:

```conf
# Optimisations pour RPi
shared_buffers = 128MB
effective_cache_size = 512MB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 2
```

### 2. Optimisations Redis

Éditer `/etc/redis/redis.conf`:

```conf
# Optimisations pour RPi
maxmemory 256mb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### 3. Configuration du firewall

```bash
# Ouvrir le port de l'API
sudo ufw allow 8000/tcp

# Ou pour un accès local uniquement
sudo ufw allow from 192.168.1.0/24 to any port 8000
```

## Monitoring

### 1. Logs

```bash
# Logs de l'API
sudo journalctl -u jobhunter-api -f

# Logs du worker
sudo journalctl -u jobhunter-worker -f

# Logs de l'application
tail -f logs/jobhunter.log
```

### 2. Métriques

```bash
# Vérifier les métriques
curl http://localhost:8000/api/v1/monitoring/metrics

# Vérifier la santé
curl http://localhost:8000/api/v1/health/detailed
```

### 3. Surveillance des ressources

```bash
# CPU et mémoire
htop

# Disque
df -h

# Réseau
iftop
```

## Dépannage

### Problèmes courants

1. **Erreur de connexion à la base de données**
   - Vérifier que PostgreSQL est démarré
   - Vérifier les credentials dans `.env`

2. **Erreur de connexion à Redis**
   - Vérifier que Redis est démarré
   - Vérifier l'URL Redis dans `.env`

3. **Mémoire insuffisante**
   - Activer `LOW_MEMORY_MODE=true`
   - Réduire `MAX_WORKERS`

4. **Scraping trop lent**
   - Augmenter `SCRAPING_DELAY_MIN` et `SCRAPING_DELAY_MAX`
   - Réduire `SCRAPING_CONCURRENT_REQUESTS`

### Logs de debug

```bash
# Activer le mode debug
echo "DEBUG=true" >> .env

# Redémarrer l'API
sudo systemctl restart jobhunter-api
```

## Mise à jour

```bash
# Sauvegarder la base de données
pg_dump jobhunter > backup_$(date +%Y%m%d).sql

# Mettre à jour le code
git pull origin main

# Mettre à jour les dépendances
pip install -r requirements.txt

# Appliquer les migrations
alembic upgrade head

# Redémarrer les services
sudo systemctl restart jobhunter-api
sudo systemctl restart jobhunter-worker
sudo systemctl restart jobhunter-beat
```