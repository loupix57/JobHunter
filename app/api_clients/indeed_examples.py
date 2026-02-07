"""
Exemples d'utilisation avancée du client Indeed avec tous les critères.

Ce fichier montre comment utiliser tous les critères de recherche
disponibles dans l'API Indeed.
"""

import asyncio
import logging
from app.api_clients.indeed import IndeedAPIClient
from app.api_clients.config import get_api_config, is_api_configured

logger = logging.getLogger(__name__)


async def example_basic_search():
    """Exemple de recherche basique."""
    print("=== Recherche basique ===")
    
    if not is_api_configured('indeed'):
        print("Indeed API non configuré - utilise l'API Guest")
        from app.api_clients.indeed import IndeedGuestAPIClient
        client = IndeedGuestAPIClient()
    else:
        config = get_api_config('indeed')
        client = IndeedAPIClient(**config)
    
    async with client:
        jobs = await client.search_jobs(
            keywords='développeur python',
            location='Paris',
            limit=5
        )
        
        print(f"Trouvé {len(jobs)} offres")
        for job in jobs:
            print(f"- {job.get('jobtitle', 'N/A')} chez {job.get('company', 'N/A')}")


async def example_advanced_criteria():
    """Exemple avec critères avancés."""
    print("\n=== Recherche avec critères avancés ===")
    
    if not is_api_configured('indeed'):
        print("Indeed API non configuré")
        return
        
    config = get_api_config('indeed')
    client = IndeedAPIClient(**config)
    
    async with client:
        jobs = await client.search_jobs(
            keywords='data scientist',
            location='Lyon',
            limit=10,
            # Critères de tri et organisation
            sort='relevance',
            radius=50,
            
            # Type d'emploi et contrat
            employment_type='F',  # CDI
            job_type='fulltime',
            
            # Filtres temporels
            fromage='7',  # 7 derniers jours
            filter=1,     # Filtre de duplication activé
            
            # Filtres salariaux
            salary='salary',  # Avec salaire
            salary_min=40000,
            salary_max=80000,
            
            # Niveau d'expérience
            experience_level='2',  # Mid Level
            
            # Entreprise
            company='startup',
            
            # Géolocalisation
            latlong=1,
            
            # Paramètres techniques
            hl='fr',
            v='2'
        )
        
        print(f"Trouvé {len(jobs)} offres avec critères avancés")
        for job in jobs:
            print(f"- {job.get('jobtitle', 'N/A')} chez {job.get('company', 'N/A')}")
            print(f"  Localisation: {job.get('formattedLocation', 'N/A')}")
            print(f"  Date: {job.get('date', 'N/A')}")


async def example_search_by_company():
    """Exemple de recherche par entreprise."""
    print("\n=== Recherche par entreprise ===")
    
    if not is_api_configured('indeed'):
        print("Indeed API non configuré")
        return
        
    config = get_api_config('indeed')
    client = IndeedAPIClient(**config)
    
    async with client:
        jobs = await client.get_company_jobs(
            company='Google',
            location='Paris',
            limit=5,
            employment_type='F',  # CDI uniquement
            fromage='30'  # 30 derniers jours
        )
        
        print(f"Trouvé {len(jobs)} offres chez Google")


async def example_salary_research():
    """Exemple de recherche de données salariales."""
    print("\n=== Recherche de données salariales ===")
    
    if not is_api_configured('indeed'):
        print("Indeed API non configuré")
        return
        
    config = get_api_config('indeed')
    client = IndeedAPIClient(**config)
    
    async with client:
        salary_data = await client.get_salary_data(
            job_title='développeur python',
            location='Paris'
        )
        
        print(f"Données salariales: {salary_data}")


async def example_criteria_helpers():
    """Exemple d'utilisation des méthodes utilitaires."""
    print("\n=== Critères disponibles ===")
    
    # Types de contrats
    employment_types = IndeedAPIClient.get_employment_types()
    print("Types de contrats:")
    for code, desc in employment_types.items():
        print(f"  {code}: {desc}")
    
    # Niveaux d'expérience
    experience_levels = IndeedAPIClient.get_experience_levels()
    print("\nNiveaux d'expérience:")
    for code, desc in experience_levels.items():
        print(f"  {code}: {desc}")
    
    # Types d'emploi
    job_types = IndeedAPIClient.get_job_types()
    print("\nTypes d'emploi:")
    for code, desc in job_types.items():
        print(f"  {code}: {desc}")
    
    # Options de tri
    sort_options = IndeedAPIClient.get_sort_options()
    print("\nOptions de tri:")
    for code, desc in sort_options.items():
        print(f"  {code}: {desc}")
    
    # Filtres d'âge
    age_filters = IndeedAPIClient.get_age_filters()
    print("\nFiltres d'âge:")
    for code, desc in age_filters.items():
        print(f"  {code}: {desc}")


async def example_simplified_search():
    """Exemple de recherche simplifiée."""
    print("\n=== Recherche simplifiée ===")
    
    if not is_api_configured('indeed'):
        print("Indeed API non configuré")
        return
        
    config = get_api_config('indeed')
    client = IndeedAPIClient(**config)
    
    async with client:
        jobs = await client.search_with_criteria(
            keywords='ingénieur logiciel',
            location='Marseille',
            employment_type='F',  # CDI
            experience_level='2',  # Mid Level
            salary_min=45000,
            salary_max=70000,
            fromage='14',  # 2 semaines
            radius=30,
            sort='date',
            limit=5
        )
        
        print(f"Trouvé {len(jobs)} offres avec recherche simplifiée")


async def example_pagination():
    """Exemple de pagination."""
    print("\n=== Pagination ===")
    
    if not is_api_configured('indeed'):
        print("Indeed API non configuré")
        return
        
    config = get_api_config('indeed')
    client = IndeedAPIClient(**config)
    
    async with client:
        total_jobs = []
        
        # Première page
        jobs_page1 = await client.search_jobs(
            keywords='marketing digital',
            location='Toulouse',
            start=0,
            limit=25
        )
        total_jobs.extend(jobs_page1)
        print(f"Page 1: {len(jobs_page1)} offres")
        
        # Deuxième page
        if len(jobs_page1) == 25:  # Si on a eu le maximum, il y a peut-être plus
            jobs_page2 = await client.search_jobs(
                keywords='marketing digital',
                location='Toulouse',
                start=25,
                limit=25
            )
            total_jobs.extend(jobs_page2)
            print(f"Page 2: {len(jobs_page2)} offres")
        
        print(f"Total: {len(total_jobs)} offres")


async def example_categories():
    """Exemple de récupération des catégories."""
    print("\n=== Catégories d'emploi ===")
    
    if not is_api_configured('indeed'):
        print("Indeed API non configuré")
        return
        
    config = get_api_config('indeed')
    client = IndeedAPIClient(**config)
    
    async with client:
        categories = await client.get_job_categories()
        print(f"Trouvé {len(categories)} catégories")
        
        # Affiche les 5 premières catégories
        for i, category in enumerate(categories[:5]):
            print(f"  {i+1}. {category}")


async def main():
    """Fonction principale pour exécuter tous les exemples."""
    print("Démarrage des exemples Indeed avancés...")
    
    # Configure le logging
    logging.basicConfig(level=logging.INFO)
    
    try:
        await example_basic_search()
        await example_advanced_criteria()
        await example_search_by_company()
        await example_salary_research()
        await example_criteria_helpers()
        await example_simplified_search()
        await example_pagination()
        await example_categories()
        
    except Exception as e:
        logger.error(f"Erreur lors de l'exécution des exemples: {e}")
        
    print("\nExemples Indeed terminés!")


if __name__ == "__main__":
    asyncio.run(main())