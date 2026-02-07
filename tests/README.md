# Tests des Scrapers JobHunter

Ce dossier contient tous les tests unitaires pour vérifier le bon fonctionnement des scrapers sur Metz et les emplois informatiques.

## Structure des tests

```
tests/
├── __init__.py
├── conftest.py                    # Configuration pytest et fixtures
├── pytest.ini                    # Configuration pytest spécifique
├── run_scraper_tests.py          # Script pour exécuter tous les tests
└── test_scrapers/
    ├── test_base.py              # Tests de la classe de base
    ├── test_indeed.py            # Tests du scraper Indeed
    ├── test_hellowork.py         # Tests du scraper HelloWork
    ├── test_linkedin.py          # Tests du scraper LinkedIn
    ├── test_france_travail.py    # Tests du scraper France Travail
    ├── test_actual.py            # Tests du scraper Actual
    └── test_manager_integration.py # Tests d'intégration
```

## Configuration

Les tests utilisent :
- **Base de données** : SQLite en mémoire pour les tests
- **Localisation** : Metz, Moselle
- **Secteur** : Informatique (développeur, programmeur, analyste, etc.)
- **Configuration** : Mode développement avec délais réduits

## Installation des dépendances

```bash
# Installer les dépendances de test
pip install -r requirements-test.txt

# Ou utiliser les dépendances dev existantes
pip install -r requirements-dev.txt
```

## Exécution des tests

### Tous les tests
```bash
# Depuis la racine du projet
python tests/run_scraper_tests.py

# Ou avec pytest directement
pytest tests/test_scrapers/ -v
```

### Tests d'un scraper spécifique
```bash
# Test Indeed uniquement
python tests/run_scraper_tests.py --scraper indeed

# Test HelloWork uniquement
python tests/run_scraper_tests.py --scraper hellowork

# Test LinkedIn uniquement
python tests/run_scraper_tests.py --scraper linkedin

# Test France Travail uniquement
python tests/run_scraper_tests.py --scraper france_travail

# Test Actual uniquement
python tests/run_scraper_tests.py --scraper actual
```

### Tests avec pytest directement
```bash
# Test d'un fichier spécifique
pytest tests/test_scrapers/test_indeed.py -v

# Test avec couverture
pytest tests/test_scrapers/ --cov=app.scrapers --cov-report=html

# Test en parallèle
pytest tests/test_scrapers/ -n auto
```

## Types de tests

### Tests unitaires
- **Initialisation** : Vérification de la configuration des scrapers
- **Parsing** : Extraction et nettoyage des données
- **Gestion d'erreurs** : Timeouts, erreurs HTTP, etc.
- **Fonctions utilitaires** : Extraction de salaire, localisation, etc.

### Tests d'intégration
- **Scraping complet** : Test du flux complet de scraping
- **Gestionnaire** : Test du ScrapingManager
- **Base de données** : Sauvegarde et récupération des offres

### Tests spécifiques Metz + Informatique
- **Localisation** : Vérification que Metz est bien utilisé
- **Mots-clés** : Test avec des termes informatiques variés
- **Filtres** : CDI, expérience junior/senior, etc.

## Configuration des tests

Les tests utilisent des mocks pour éviter les appels réseau réels :
- **HTML mocké** : Réponses HTML simulées pour chaque site
- **JSON mocké** : Réponses API simulées (France Travail)
- **Sessions mockées** : Sessions HTTP simulées

## Exemples de données de test

### Offres d'emploi mockées
```python
{
    "title": "Développeur Python",
    "company_name": "TechCorp Metz",
    "location": "Metz, Moselle",
    "description": "Développement d'applications Python",
    "salary_min": 35000.0,
    "salary_max": 45000.0,
    "job_type": "CDI",
    "contract_type": "Temps plein"
}
```

### Paramètres de recherche
```python
{
    "search_terms": ["développeur informatique", "programmeur", "analyste"],
    "location": "Metz",
    "max_pages": 2,
    "contract_type": "CDI",
    "experience": "junior"
}
```

## Résultats attendus

Les tests vérifient :
- ✅ **Succès du scraping** : `result.success == True`
- ✅ **Offres trouvées** : `result.offers_found > 0`
- ✅ **Gestion d'erreurs** : `result.errors == 0`
- ✅ **Localisation Metz** : Présence de "Metz" dans les résultats
- ✅ **Secteur informatique** : Termes techniques présents

## Dépannage
## Fixtures HTML réelles (recommandé)

Pour fiabiliser le parsing, vous pouvez fournir des pages HTML réelles d'Actual:

- Placez les fichiers ici: `tests/fixtures/actual/`
  - ex: `tests/fixtures/actual/list_metz_informatique.html`
  - ex: `tests/fixtures/actual/detail_offre_xxx.html`
- Ou bien définissez la variable d'environnement pour pointer vers un fichier local:

```bash
set ACTUAL_LIST_HTML=C:\\chemin\\vers\\list_metz_informatique.html  # Windows PowerShell
# ou
export ACTUAL_LIST_HTML=/path/to/list_metz_informatique.html             # macOS/Linux
```

Le test `test_real_html_list_parsing_if_present` utilisera automatiquement ce fichier s'il existe.

### Erreurs communes
1. **ImportError** : Vérifier que le PYTHONPATH inclut le répertoire racine
2. **DatabaseError** : Vérifier que SQLite est installé
3. **AsyncError** : Vérifier que pytest-asyncio est installé

### Logs de debug
```bash
# Tests avec logs détaillés
pytest tests/test_scrapers/ -v -s --log-cli-level=DEBUG
```

## Contribution

Pour ajouter de nouveaux tests :
1. Créer un fichier `test_nouveau_scraper.py`
2. Hériter des fixtures de `conftest.py`
3. Ajouter des tests spécifiques Metz + informatique
4. Mettre à jour `run_scraper_tests.py` si nécessaire