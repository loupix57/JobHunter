# Guide de scraping JobHunter

## Vue d'ensemble

Le système de scraping de JobHunter est conçu pour extraire des offres d'emploi de plusieurs sites web de manière efficace et respectueuse. Il est optimisé pour fonctionner sur un Raspberry Pi 3B+ avec des ressources limitées.

## Sites supportés

### 1. Indeed
- **URL**: https://fr.indeed.com
- **Type**: Site d'emploi généraliste
- **Filtres supportés**: localisation, type de contrat, expérience, salaire, télétravail

### 2. HelloWork
- **URL**: https://www.hellowork.com
- **Type**: Site d'emploi français
- **Filtres supportés**: localisation, distance, type de contrat, expérience, salaire

### 3. LinkedIn
- **URL**: https://www.linkedin.com/jobs
- **Type**: Réseau professionnel
- **Filtres supportés**: localisation, filtre temporel, type de contrat, expérience

### 4. France Travail (Pôle Emploi)
- **URL**: https://candidat.francetravail.fr
- **Type**: Service public
- **Filtres supportés**: localisation, rayon, type de contrat, expérience, salaire

### 5. Actual
- **URL**: https://www.actual.fr
- **Type**: Intérim
- **Filtres supportés**: localisation, rayon, type de contrat, expérience, salaire

## Architecture du scraping

### BaseScraper

Tous les scrapers héritent de la classe `BaseScraper` qui fournit:

- Gestion des sessions HTTP asynchrones
- Rotation des proxies et User-Agents
- Rate limiting adaptatif
- Retry automatique
- Délais aléatoires
- Nettoyage des données

### ScrapingManager

Le `ScrapingManager` orchestre l'exécution des scrapers:

- Exécution parallèle limitée (2 workers sur RPi)
- Gestion des erreurs
- Agrégation des résultats
- Monitoring des performances

## Configuration

### Variables d'environnement

```env
# Délais de scraping (secondes)
SCRAPING_DELAY_MIN=1
SCRAPING_DELAY_MAX=3

# Requêtes concurrentes
SCRAPING_CONCURRENT_REQUESTS=2

# Nombre de tentatives
SCRAPING_RETRY_TIMES=3

# Timeout (secondes)
SCRAPING_TIMEOUT=30

# Rotation des proxies
PROXY_ROTATION=true
PROXY_LIST=proxy1:port,proxy2:port

# Rotation des User-Agents
USER_AGENT_ROTATION=true
```

### Optimisations Raspberry Pi

```env
# Mode RPi
RPI_MODE=true
LOW_MEMORY_MODE=true
MAX_WORKERS=2
```

## Utilisation

### Scraping via API

#### Démarrage d'une tâche

```bash
curl -X POST "http://localhost:8000/api/v1/scraping/start" \
  -H "Content-Type: application/json" \
  -d '{
    "search_terms": ["développeur python", "data scientist"],
    "sites": ["indeed", "linkedin"],
    "location": "Paris",
    "max_pages": 10,
    "days": 7,
    "contract_type": "CDI",
    "experience": "senior",
    "salary": "50000",
    "remote": true
  }'
```

#### Vérification du statut

```bash
curl "http://localhost:8000/api/v1/scraping/status/{task_id}"
```

### Scraping programmé

Le système inclut des tâches programmées:

- **Scraping quotidien**: 6h du matin
- **Scraping intérim**: 8h du matin
- **Nettoyage**: 2h du matin
- **Déduplication**: 3h du matin

### Scraping via code

```python
from app.scrapers.manager import scraping_manager

# Scraping de tous les sites
results = await scraping_manager.scrape_all_sites(
    search_terms=["développeur", "ingénieur"],
    location="France",
    max_pages=5
)

# Scraping de sites spécifiques
results = await scraping_manager.scrape_specific_sites(
    site_names=["indeed", "linkedin"],
    search_terms=["data scientist"],
    location="Paris",
    max_pages=3
)
```

## Gestion des données

### Extraction des informations

Chaque scraper extrait:

- **Informations de base**: titre, entreprise, localisation
- **Détails du poste**: type de contrat, expérience, éducation
- **Rémunération**: salaire min/max, devise, période
- **Contenu**: description, compétences, avantages
- **Métadonnées**: URL, date de publication, source

### Nettoyage des données

Le service `DataCleaningService` nettoie:

- Suppression des espaces multiples
- Suppression des caractères de contrôle
- Suppression des balises HTML
- Validation des URLs
- Normalisation des compétences

### Déduplication

Le service `DeduplicationService` utilise:

- Algorithme de similarité fuzzy
- Comparaison titre/entreprise/localisation
- Seuils configurables
- Fusion automatique des offres

## Gestion des erreurs

### Types d'erreurs

1. **Erreurs réseau**: timeout, connexion refusée
2. **Erreurs de parsing**: HTML malformé, sélecteurs obsolètes
3. **Erreurs de rate limiting**: trop de requêtes
4. **Erreurs de validation**: données invalides

### Stratégies de récupération

- **Retry automatique**: 3 tentatives avec délais croissants
- **Fallback**: utilisation de sélecteurs alternatifs
- **Logging**: enregistrement détaillé des erreurs
- **Monitoring**: alertes en cas de problèmes récurrents

## Monitoring

### Métriques de scraping

- Nombre d'offres trouvées
- Nombre d'offres nouvelles
- Nombre de doublons
- Nombre d'erreurs
- Durée d'exécution

### Alertes

- Taux d'erreur élevé
- Aucune offre trouvée
- Temps d'exécution anormal
- Utilisation excessive des ressources

## Bonnes pratiques

### Respect des sites

- Délais respectueux entre requêtes
- Rotation des User-Agents
- Utilisation de proxies si nécessaire
- Respect des robots.txt

### Performance

- Limitation du nombre de requêtes concurrentes
- Mise en cache des sessions
- Nettoyage régulier des données
- Monitoring des ressources

### Maintenance

- Mise à jour des sélecteurs CSS
- Tests réguliers des scrapers
- Surveillance des changements de structure
- Documentation des modifications

## Dépannage

### Problèmes courants

1. **Scraping trop lent**
   - Augmenter les délais
   - Réduire les requêtes concurrentes
   - Vérifier la connectivité réseau

2. **Aucune offre trouvée**
   - Vérifier les sélecteurs CSS
   - Tester manuellement les URLs
   - Vérifier les filtres de recherche

3. **Erreurs de parsing**
   - Mettre à jour les sélecteurs
   - Vérifier la structure HTML
   - Ajouter des fallbacks

4. **Rate limiting**
   - Augmenter les délais
   - Utiliser des proxies
   - Réduire la fréquence

### Logs de debug

```bash
# Activer le mode debug
echo "DEBUG=true" >> .env

# Vérifier les logs
tail -f logs/scraping.log

# Logs détaillés
tail -f logs/jobhunter.log | grep scraping
```

## Ajout de nouveaux scrapers

### 1. Créer la classe

```python
from app.scrapers.base import BaseScraper, ScrapingResult
from app.models.job_offer import JobOffer

class MonScraper(BaseScraper):
    def __init__(self):
        super().__init__("mon_site")
        self.base_url = "https://mon-site.com"
        self.search_url = "https://mon-site.com/recherche"
    
    async def scrape_jobs(self, search_terms, **filters):
        # Implémentation du scraping
        pass
    
    def _parse_job_offer(self, raw_data):
        # Parsing d'une offre
        pass
```

### 2. Ajouter au manager

```python
# Dans app/scrapers/manager.py
self.scrapers = {
    'indeed': IndeedScraper,
    'mon_site': MonScraper,  # Ajouter ici
}
```

### 3. Tester

```python
# Test du scraper
scraper = MonScraper()
result = await scraper.scrape_jobs(["test"])
print(result)
```

## Configuration avancée

### Proxies

```env
# Liste de proxies (format: host:port)
PROXY_LIST=proxy1.example.com:8080,proxy2.example.com:8080
PROXY_ROTATION=true
```

### User-Agents

```env
# Rotation automatique des User-Agents
USER_AGENT_ROTATION=true
```

### Délais adaptatifs

```python
# Délais basés sur la charge système
if cpu_percent > 80:
    delay_min = 2
    delay_max = 5
else:
    delay_min = 1
    delay_max = 3
```