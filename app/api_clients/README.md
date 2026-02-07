# Clients API pour JobHunter

Ce module contient les clients pour accéder aux APIs des plateformes d'emploi comme Indeed, LinkedIn, France Travail, etc.

## Structure

```
app/api_clients/
├── __init__.py          # Exports principaux
├── base.py              # Classe de base pour tous les clients
├── indeed.py            # Client Indeed (officiel + guest)
├── linkedin.py          # Client LinkedIn (officiel + guest)
├── france_travail.py    # Client France Travail
├── config.py            # Configuration des clients
├── manager.py           # Gestionnaire centralisé
├── examples.py          # Exemples d'utilisation
└── README.md           # Cette documentation
```

## Configuration

### Variables d'environnement

Ajoutez ces variables dans votre fichier `.env` :

```bash
# Indeed Publisher API
INDEED_PUBLISHER_ID=your_publisher_id
INDEED_COUNTRY=fr
INDEED_USER_IP=your_ip
INDEED_USER_AGENT=your_user_agent

# LinkedIn API
LINKEDIN_CLIENT_ID=your_client_id
LINKEDIN_CLIENT_SECRET=your_client_secret
LINKEDIN_ACCESS_TOKEN=your_access_token

# France Travail API
FRANCE_TRAVAIL_API_KEY=your_api_key
```

### Obtenir les clés API

#### Indeed Publisher API
1. Allez sur [Indeed Publisher Program](https://www.indeed.com/publisher)
2. Créez un compte
3. Obtenez votre Publisher ID

#### LinkedIn API
1. Allez sur [LinkedIn Developer Portal](https://developer.linkedin.com/)
2. Créez une application
3. Obtenez les clés Client ID et Client Secret
4. Générez un token d'accès

#### France Travail API
1. Allez sur [France Travail API](https://pole-emploi.io/data/documentation)
2. Créez un compte développeur
3. Obtenez votre clé API

## Utilisation

### Utilisation simple avec le gestionnaire

```python
from app.api_clients import api_manager

async def search_jobs():
    async with api_manager:
        results = await api_manager.search_jobs_unified(
            keywords='développeur python',
            location='Paris',
            limit_per_api=25
        )
        
        for api_name, jobs in results.items():
            print(f"{api_name}: {len(jobs)} offres")

# Exécution
import asyncio
asyncio.run(search_jobs())
```

### Utilisation d'un client spécifique

```python
from app.api_clients import IndeedAPIClient, get_api_config

async def search_indeed():
    config = get_api_config('indeed')
    client = IndeedAPIClient(**config)
    
    async with client:
        jobs = await client.search_jobs(
            keywords='data scientist',
            location='Lyon',
            limit=10,
            sort='date',
            fromage='7'  # 7 derniers jours
        )
        
        for job in jobs:
            print(f"{job['jobtitle']} chez {job['company']}")

asyncio.run(search_indeed())
```

### Recherche avec filtres avancés

```python
# Indeed avec tous les critères disponibles
jobs = await client.search_jobs(
    keywords='data scientist',
    location='Lyon',
    limit=25,
    
    # Tri et organisation
    sort='relevance',     # 'date' ou 'relevance'
    radius=50,            # Rayon en km (max 100)
    
    # Type d'emploi et contrat
    employment_type='F',  # 'F'=CDI, 'P'=CDD, 'C'=Contract, 'T'=Temporary, 'V'=Volunteer, 'I'=Internship, 'O'=Other
    job_type='fulltime',  # 'fulltime', 'parttime', 'contract', 'internship', 'temporary'
    
    # Filtres temporels
    fromage='7',          # '1', '3', '7', '14', '30' jours
    filter=1,             # Filtre de duplication (0=désactivé, 1=activé)
    
    # Filtres salariaux
    salary='salary',      # 'salary'=avec salaire, 'hourly'=à l'heure
    salary_min=40000,     # Salaire minimum
    salary_max=80000,     # Salaire maximum
    
    # Niveau d'expérience
    experience_level='2', # '1'=Entry, '2'=Mid, '3'=Senior, '4'=Executive
    
    # Entreprise et géolocalisation
    company='startup',    # Nom de l'entreprise
    latlong=1,            # Inclure coordonnées GPS (0=non, 1=oui)
    
    # Filtres géographiques
    department='69',      # Code département (France)
    region='84',          # Code région
    city='Lyon',          # Ville spécifique
    
    # Filtres de contenu
    industry='IT',        # Secteur d'activité
    job_function='data',  # Fonction métier
    education_level='bachelor', # Niveau d'éducation
    
    # Paramètres techniques
    channel='api',        # Canal de recherche
    hl='fr',              # Langue ('fr', 'en', etc.)
    v='2'                 # Version API
)

# Recherche simplifiée avec critères courants
jobs = await client.search_with_criteria(
    keywords='ingénieur logiciel',
    location='Marseille',
    employment_type='F',  # CDI
    experience_level='2', # Mid Level
    salary_min=45000,
    salary_max=70000,
    fromage='14',         # 2 semaines
    radius=30,
    sort='date',
    limit=10
)

# France Travail avec filtres
jobs = await client.search_jobs(
    keywords='infirmier',
    location='75',        # Paris
    contract_type='CDI',
    experience_level='E', # Expérimenté
    publication_date='7'  # 7 derniers jours
)
```

## Critères de recherche disponibles

### Indeed - Tous les critères supportés

#### Tri et organisation
- `sort`: 'date' (défaut), 'relevance'
- `radius`: Rayon de recherche en km (défaut: 25, max: 100)

#### Type d'emploi et contrat
- `employment_type`: 'F'=CDI, 'P'=CDD, 'C'=Contract, 'T'=Temporary, 'V'=Volunteer, 'I'=Internship, 'O'=Other
- `job_type`: 'fulltime', 'parttime', 'contract', 'internship', 'temporary'

#### Filtres temporels
- `fromage`: '1', '3', '7', '14', '30' jours
- `filter`: Filtre de duplication (0=désactivé, 1=activé)

#### Filtres salariaux
- `salary`: 'salary'=avec salaire, 'hourly'=à l'heure
- `salary_min`: Salaire minimum
- `salary_max`: Salaire maximum

#### Niveau d'expérience
- `experience_level`: '1'=Entry, '2'=Mid, '3'=Senior, '4'=Executive

#### Entreprise et géolocalisation
- `company`: Nom de l'entreprise
- `latlong`: Inclure coordonnées GPS (0=non, 1=oui)

#### Filtres géographiques
- `department`: Code département (France)
- `region`: Code région
- `city`: Ville spécifique

#### Filtres de contenu
- `industry`: Secteur d'activité
- `job_function`: Fonction métier
- `education_level`: Niveau d'éducation requis

#### Paramètres techniques
- `user_ip`: IP de l'utilisateur (recommandé)
- `user_agent`: User agent (recommandé)
- `hl`: Langue ('fr', 'en', etc.)
- `v`: Version API (défaut: 2)

### Méthodes utilitaires

```python
# Obtenir les critères disponibles
employment_types = IndeedAPIClient.get_employment_types()
experience_levels = IndeedAPIClient.get_experience_levels()
job_types = IndeedAPIClient.get_job_types()
sort_options = IndeedAPIClient.get_sort_options()
age_filters = IndeedAPIClient.get_age_filters()

print("Types de contrats:", employment_types)
# {'F': 'CDI (Full-time)', 'P': 'CDD (Part-time)', ...}
```

## APIs supportées

### Indeed
- **API officielle** : Publisher API (gratuite, limitée)
- **API Guest** : Non officielle (fallback)
- **Fonctionnalités** : Recherche avec 20+ critères, détails, catégories, salaires
- **Limitations** : 25 résultats max par requête

### LinkedIn
- **API officielle** : Talent Solutions (payante, approbation requise)
- **API Guest** : Non officielle (fallback)
- **Fonctionnalités** : Recherche, détails, entreprises
- **Limitations** : Rate limiting strict

### France Travail
- **API officielle** : Gratuite avec clé API
- **Fonctionnalités** : Recherche, détails, catégories, géographie
- **Limitations** : 150 résultats max par requête

## Gestion des erreurs

```python
from app.api_clients import APIError

try:
    jobs = await client.search_jobs(keywords='python')
except APIError as e:
    print(f"Erreur API: {e}")
except Exception as e:
    print(f"Erreur inattendue: {e}")
```

## Rate Limiting

Tous les clients gèrent automatiquement le rate limiting :
- Délais configurables entre les requêtes
- Retry automatique en cas de rate limit (429)
- Backoff exponentiel

## Logging

```python
import logging

# Active les logs détaillés
logging.basicConfig(level=logging.DEBUG)

# Les clients loggent automatiquement :
# - Les requêtes effectuées
# - Les erreurs rencontrées
# - Les informations de rate limiting
```

## Exemples complets

Voir le fichier `examples.py` pour des exemples détaillés d'utilisation.

## Notes importantes

1. **Indeed** : L'API Sponsored Jobs est maintenant payante (3$/appel depuis octobre 2024)
2. **LinkedIn** : L'accès à l'API officielle nécessite une approbation commerciale
3. **APIs Guest** : Non officielles, peuvent changer sans préavis
4. **Rate Limiting** : Respectez les limites pour éviter les blocages
5. **Clés API** : Gardez vos clés secrètes et ne les commitez jamais

## Support

Pour toute question ou problème :
1. Vérifiez la configuration des clés API
2. Consultez les logs pour les erreurs détaillées
3. Testez avec les exemples fournis
4. Vérifiez la documentation officielle des APIs