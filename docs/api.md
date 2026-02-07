# Documentation API JobHunter

## Base URL

```
http://localhost:8000/api/v1
```

## Authentification

Actuellement, l'API ne nécessite pas d'authentification. Dans un environnement de production, il est recommandé d'ajouter une authentification.

## Endpoints

### Santé de l'API

#### GET /health

Vérification de santé basique.

**Réponse:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "version": "1.0.0"
}
```

#### GET /health/detailed

Vérification de santé détaillée avec métriques système.

**Réponse:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "database": "healthy",
  "system": {
    "cpu_percent": 45.2,
    "memory_percent": 67.8,
    "disk_percent": 23.4,
    "rpi_mode": true,
    "warnings": []
  },
  "version": "1.0.0"
}
```

### Offres d'emploi

#### GET /jobs

Récupère la liste des offres d'emploi avec filtres et pagination.

**Paramètres de requête:**

| Paramètre | Type | Description | Exemple |
|-----------|------|-------------|---------|
| `skip` | integer | Nombre d'éléments à ignorer | `0` |
| `limit` | integer | Nombre d'éléments à retourner (max 100) | `20` |
| `search` | string | Terme de recherche | `"développeur"` |
| `location` | string | Localisation | `"Paris"` |
| `job_type` | string | Type de contrat | `"CDI"` |
| `company` | string | Nom de l'entreprise | `"Google"` |
| `salary_min` | float | Salaire minimum | `30000` |
| `salary_max` | float | Salaire maximum | `60000` |
| `remote` | boolean | Télétravail | `true` |
| `days` | integer | Offres des X derniers jours | `7` |
| `sort_by` | string | Champ de tri | `"created_at"` |
| `sort_order` | string | Ordre de tri | `"desc"` |

**Exemple de requête:**
```bash
curl "http://localhost:8000/api/v1/jobs?search=développeur&location=Paris&limit=10"
```

**Réponse:**
```json
{
  "jobs": [
    {
      "id": "uuid",
      "external_id": "12345",
      "source_site": "indeed",
      "title": "Développeur Python",
      "company_name": "TechCorp",
      "location": "Paris, France",
      "job_type": "CDI",
      "salary_min": 45000.0,
      "salary_max": 60000.0,
      "description": "Description du poste...",
      "url": "https://indeed.fr/viewjob?jk=12345",
      "published_date": "2024-01-01T10:00:00Z",
      "created_at": "2024-01-01T12:00:00Z"
    }
  ],
  "total": 150,
  "skip": 0,
  "limit": 10,
  "has_more": true
}
```

#### GET /jobs/{job_id}

Récupère une offre d'emploi par son ID.

**Paramètres de chemin:**
- `job_id` (string): ID de l'offre d'emploi

**Réponse:**
```json
{
  "id": "uuid",
  "external_id": "12345",
  "source_site": "indeed",
  "title": "Développeur Python",
  "company_name": "TechCorp",
  "location": "Paris, France",
  "job_type": "CDI",
  "salary_min": 45000.0,
  "salary_max": 60000.0,
  "description": "Description du poste...",
  "url": "https://indeed.fr/viewjob?jk=12345",
  "published_date": "2024-01-01T10:00:00Z",
  "created_at": "2024-01-01T12:00:00Z"
}
```

#### GET /jobs/stats

Récupère les statistiques des offres d'emploi.

**Réponse:**
```json
{
  "total_jobs": 1500,
  "active_jobs": 1200,
  "duplicates": 50,
  "recent_jobs": 25,
  "job_types": {
    "CDI": 800,
    "CDD": 300,
    "Stage": 100
  },
  "sources": {
    "indeed": 600,
    "linkedin": 400,
    "hellowork": 300
  }
}
```

#### GET /jobs/search/suggestions

Récupère des suggestions de recherche.

**Paramètres de requête:**
- `q` (string, requis): Terme de recherche (min 2 caractères)
- `limit` (integer): Nombre de suggestions (max 50)

**Exemple:**
```bash
curl "http://localhost:8000/api/v1/jobs/search/suggestions?q=développeur&limit=5"
```

**Réponse:**
```json
{
  "titles": [
    "Développeur Python",
    "Développeur JavaScript",
    "Développeur Full Stack"
  ],
  "locations": [
    "Paris, France",
    "Lyon, France",
    "Marseille, France"
  ],
  "companies": [
    "Google",
    "Microsoft",
    "Amazon"
  ]
}
```

### Scraping

#### POST /scraping/start

Démarre une tâche de scraping.

**Corps de la requête:**
```json
{
  "search_terms": ["développeur", "ingénieur"],
  "sites": ["indeed", "linkedin"],
  "location": "France",
  "max_pages": 10,
  "days": 7,
  "contract_type": "CDI",
  "experience": "senior",
  "salary": "50000",
  "remote": true
}
```

**Réponse:**
```json
{
  "task_id": "uuid",
  "status": "started",
  "message": "Scraping task started successfully"
}
```

#### GET /scraping/status/{task_id}

Récupère le statut d'une tâche de scraping.

**Paramètres de chemin:**
- `task_id` (string): ID de la tâche

**Réponse:**
```json
{
  "status": "PROGRESS",
  "progress": 45,
  "meta": {
    "status": "Scraping Indeed...",
    "progress": 45
  }
}
```

**Statuts possibles:**
- `PENDING`: Tâche en attente
- `PROGRESS`: Tâche en cours
- `SUCCESS`: Tâche terminée avec succès
- `FAILURE`: Tâche échouée

#### GET /scraping/sites

Récupère la liste des sites disponibles.

**Réponse:**
```json
{
  "sites": {
    "indeed": {
      "name": "indeed",
      "base_url": "https://fr.indeed.com",
      "search_url": "https://fr.indeed.com/jobs",
      "supported_filters": ["location", "max_pages", "sort", "days", "remote"]
    },
    "linkedin": {
      "name": "linkedin",
      "base_url": "https://www.linkedin.com",
      "search_url": "https://www.linkedin.com/jobs/search",
      "supported_filters": ["location", "max_pages", "time_filter", "job_type"]
    }
  },
  "total": 5
}
```

#### GET /scraping/sites/{site_name}

Récupère les informations sur un site spécifique.

**Paramètres de chemin:**
- `site_name` (string): Nom du site

**Réponse:**
```json
{
  "name": "indeed",
  "base_url": "https://fr.indeed.com",
  "search_url": "https://fr.indeed.com/jobs",
  "supported_filters": ["location", "max_pages", "sort", "days", "remote"]
}
```

### Monitoring

#### GET /monitoring/metrics

Récupère les métriques de l'application.

**Réponse:**
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "database": {
    "total_offers": 1500,
    "active_offers": 1200,
    "duplicates": 50,
    "recent_offers": 25,
    "offers_by_site": {
      "indeed": 600,
      "linkedin": 400,
      "hellowork": 300
    },
    "recent_sessions": 3
  },
  "system": {
    "cpu_percent": 45.2,
    "memory_percent": 67.8,
    "disk_percent": 23.4,
    "rpi_mode": true,
    "low_memory_mode": true
  },
  "data_quality": {
    "total_offers": 1500,
    "active_offers": 1200,
    "duplicates": 50,
    "offers_without_company": 100,
    "offers_without_description": 50,
    "offers_without_salary": 800,
    "recent_offers": 25,
    "data_quality_score": 85.5
  }
}
```

#### GET /monitoring/performance

Récupère les métriques de performance détaillées.

**Réponse:**
```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "cpu": {
    "count": 4,
    "percent": 45.2,
    "frequency": {
      "current": 1200.0,
      "min": 600.0,
      "max": 1500.0
    }
  },
  "memory": {
    "total": 4294967296,
    "available": 2147483648,
    "percent": 67.8,
    "used": 2147483648,
    "free": 2147483648
  },
  "disk": {
    "total": 32000000000,
    "used": 7500000000,
    "free": 24500000000,
    "percent": 23.4
  },
  "network": {
    "bytes_sent": 1024000,
    "bytes_recv": 2048000,
    "packets_sent": 1000,
    "packets_recv": 2000
  },
  "process": {
    "memory_rss": 50000000,
    "memory_vms": 100000000,
    "cpu_percent": 5.2
  },
  "configuration": {
    "rpi_mode": true,
    "low_memory_mode": true,
    "max_workers": 2,
    "scraping_concurrent_requests": 2
  }
}
```

#### GET /monitoring/alerts

Récupère les alertes système.

**Réponse:**
```json
{
  "alerts": [
    {
      "level": "warning",
      "message": "CPU usage is high: 85%",
      "timestamp": "2024-01-01T12:00:00Z"
    }
  ],
  "total": 1,
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Codes d'erreur

| Code | Description |
|------|-------------|
| 200 | Succès |
| 400 | Requête invalide |
| 404 | Ressource non trouvée |
| 500 | Erreur serveur |

## Exemples d'utilisation

### Scraping complet

```bash
curl -X POST "http://localhost:8000/api/v1/scraping/start" \
  -H "Content-Type: application/json" \
  -d '{
    "search_terms": ["développeur python", "data scientist"],
    "location": "Paris",
    "max_pages": 5,
    "days": 7
  }'
```

### Recherche d'offres

```bash
curl "http://localhost:8000/api/v1/jobs?search=développeur&location=Paris&salary_min=40000&limit=20"
```

### Vérification de santé

```bash
curl "http://localhost:8000/api/v1/health/detailed"
```

## Limites et recommandations

### Limites de taux

- Maximum 100 offres par requête
- Maximum 50 suggestions de recherche
- Délais de scraping adaptatifs pour éviter la surcharge

### Recommandations

- Utiliser la pagination pour les grandes listes
- Surveiller les métriques système sur Raspberry Pi
- Configurer des alertes pour les ressources critiques