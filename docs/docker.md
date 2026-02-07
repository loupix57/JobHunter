# Docker pour JobHunter

Ce guide explique comment utiliser Docker pour déployer JobHunter sur Raspberry Pi ou tout autre système.

## 🐳 Fichiers Docker

- `Dockerfile` : Image ARM64 optimisée pour Raspberry Pi
- `Dockerfile.x86_64` : Image x86_64 pour développement PC/Mac
- `docker-compose.yml` : Orchestration complète avec PostgreSQL et Redis
- `scripts/docker-build.sh` : Script de build pour ARM64 (Raspberry Pi)
- `scripts/docker-build-x86.sh` : Script de build pour x86_64 (PC/Mac)
- `scripts/docker-build.bat` : Script de build Windows
- `scripts/docker-start.sh` : Script de démarrage Docker
- `scripts/docker-start.bat` : Script de démarrage Docker Windows
- `.dockerignore` : Fichiers exclus du build

## 🚀 Démarrage rapide

### 1. Build de l'image

**Raspberry Pi (ARM64) :**
```bash
./scripts/docker-build.sh
```

**PC/Mac (x86_64) :**
```bash
./scripts/docker-build-x86.sh
```

**Windows :**
```cmd
scripts\docker-build.bat
```

### 2. Démarrage des services

```bash
docker-compose up -d
```

### 3. Vérification

```bash
# Vérifier que tous les services sont actifs
docker-compose ps

# Voir les logs
docker-compose logs -f app

# Tester l'API
curl http://localhost:8000/api/v1/health
```

## 📊 Services inclus

| Service | Port | Description |
|---------|------|-------------|
| `app` | 8000 | API FastAPI principale |
| `postgres` | 5432 | Base de données PostgreSQL |
| `redis` | 6379 | Cache Redis |
| `celery-worker` | - | Worker pour les tâches de scraping |
| `celery-beat` | - | Scheduler pour les tâches périodiques |

## ⚙️ Configuration

### Variables d'environnement

Les variables sont configurées dans `docker-compose.yml` :

```yaml
environment:
  DATABASE_URL: postgresql://jobhunter:password@postgres:5432/jobhunter
  REDIS_URL: redis://redis:6379/0
  API_HOST: 0.0.0.0
  API_PORT: 8000
  # ... autres variables
```

### Optimisations Raspberry Pi

- `RPI_MODE=true` : Active les optimisations pour Raspberry Pi
- `LOW_MEMORY_MODE=true` : Mode mémoire limitée
- `MAX_WORKERS=2` : Limite le nombre de workers

## 🔧 Commandes utiles

### Gestion des conteneurs

```bash
# Démarrer tous les services
docker-compose up -d

# Arrêter tous les services
docker-compose down

# Redémarrer un service spécifique
docker-compose restart app

# Voir les logs en temps réel
docker-compose logs -f app
```

### Maintenance

```bash
# Nettoyer les volumes
docker-compose down -v

# Rebuild une image
docker-compose build app

# Mise à jour complète
docker-compose pull
docker-compose up -d
```

### Debug

```bash
# Accéder au conteneur
docker-compose exec app bash

# Vérifier les logs d'un service
docker-compose logs celery-worker

# Vérifier l'état des services
docker-compose ps
```

## 📁 Volumes persistants

Les données sont stockées dans des volumes Docker :

- `postgres_data` : Base de données PostgreSQL
- `redis_data` : Cache Redis
- `./logs` : Logs de l'application
- `./data` : Données de scraping

## 🔍 Monitoring

### Healthchecks

Chaque service a un healthcheck configuré :

```bash
# Vérifier l'état des healthchecks
docker-compose ps
```

### Logs

```bash
# Logs de tous les services
docker-compose logs

# Logs d'un service spécifique
docker-compose logs app
docker-compose logs celery-worker
```

## 🛠️ Développement

### Build en mode développement

```bash
# Build avec cache
docker-compose build

# Build sans cache
docker-compose build --no-cache
```

### Tests

```bash
# Exécuter les tests dans le conteneur
docker-compose exec app pytest

# Accéder au shell du conteneur
docker-compose exec app bash
```

## 🚨 Dépannage

### Problèmes courants

1. **Port déjà utilisé** :
   ```bash
   # Changer les ports dans docker-compose.yml
   ports:
     - "8001:8000"  # Au lieu de 8000:8000
   ```

2. **Mémoire insuffisante** :
   ```bash
   # Réduire le nombre de workers
   API_WORKERS=1
   MAX_WORKERS=1
   ```

3. **Build échoue** :
   ```bash
   # Nettoyer et rebuild
   docker system prune -f
   docker-compose build --no-cache
   ```

### Logs d'erreur

```bash
# Voir tous les logs
docker-compose logs

# Logs d'erreur seulement
docker-compose logs 2>&1 | grep -i error
```

## 📈 Performance

### Optimisations Raspberry Pi

- Image basée sur `python:3.9-slim`
- Build multi-stage pour réduire la taille
- Optimisations mémoire activées
- Workers limités à 2

### Monitoring des ressources

```bash
# Utilisation des ressources
docker stats

# Espace disque
docker system df
```

## 🔒 Sécurité

- Utilisateur non-root dans le conteneur
- Variables d'environnement sécurisées
- Healthchecks pour la surveillance
- Volumes isolés par service