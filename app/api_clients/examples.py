"""
Exemples d'utilisation des clients API.

Ce fichier contient des exemples d'utilisation des différents clients API
pour rechercher des offres d'emploi.
"""

import asyncio
import logging
from typing import List, Dict, Any

from .manager import api_manager
from .indeed import IndeedAPIClient
from .linkedin import LinkedInAPIClient
from .france_travail import FranceTravailAPIClient
from .config import get_api_config, is_api_configured

logger = logging.getLogger(__name__)


async def example_search_single_api():
    """Exemple de recherche sur une seule API."""
    print("=== Exemple: Recherche sur Indeed ===")
    
    # Vérifie si Indeed est configuré
    if is_api_configured('indeed'):
        config = get_api_config('indeed')
        client = IndeedAPIClient(**config)
        
        async with client:
            jobs = await client.search_jobs(
                keywords='développeur python',
                location='Paris',
                limit=10,
                sort='date',
                fromage='7'  # Offres des 7 derniers jours
            )
            
            print(f"Trouvé {len(jobs)} offres sur Indeed")
            for job in jobs[:3]:  # Affiche les 3 premières
                print(f"- {job.get('jobtitle', 'N/A')} chez {job.get('company', 'N/A')}")
    else:
        print("Indeed API non configuré")


async def example_search_multiple_apis():
    """Exemple de recherche sur plusieurs APIs simultanément."""
    print("\n=== Exemple: Recherche multi-APIs ===")
    
    async with api_manager:
        results = await api_manager.search_jobs_unified(
            keywords='data scientist',
            location='Lyon',
            apis=['indeed', 'france_travail'],  # APIs spécifiques
            limit_per_api=5
        )
        
        total_jobs = 0
        for api_name, jobs in results.items():
            print(f"{api_name}: {len(jobs)} offres")
            total_jobs += len(jobs)
            
        print(f"Total: {total_jobs} offres trouvées")


async def example_get_job_details():
    """Exemple de récupération des détails d'une offre."""
    print("\n=== Exemple: Détails d'une offre ===")
    
    async with api_manager:
        # Recherche d'abord une offre
        results = await api_manager.search_jobs_unified(
            keywords='ingénieur',
            location='Marseille',
            limit_per_api=1
        )
        
        # Récupère les détails de la première offre trouvée
        for api_name, jobs in results.items():
            if jobs:
                job_id = jobs[0].get('jobkey') or jobs[0].get('id')
                if job_id:
                    details = await api_manager.get_job_details_unified(job_id, api_name)
                    print(f"Détails de l'offre {job_id} sur {api_name}:")
                    print(f"Titre: {details.get('jobtitle', 'N/A')}")
                    print(f"Entreprise: {details.get('company', 'N/A')}")
                    print(f"Localisation: {details.get('formattedLocation', 'N/A')}")
                    break


async def example_france_travail_specific():
    """Exemple spécifique à France Travail."""
    print("\n=== Exemple: France Travail ===")
    
    if is_api_configured('france_travail'):
        config = get_api_config('france_travail')
        client = FranceTravailAPIClient(**config)
        
        async with client:
            # Recherche avec filtres spécifiques
            jobs = await client.search_jobs(
                keywords='infirmier',
                location='75',  # Paris
                limit=10,
                contract_type='CDI',
                experience_level='E',  # Expérimenté
                publication_date='7'  # 7 derniers jours
            )
            
            print(f"Trouvé {len(jobs)} offres sur France Travail")
            
            # Récupère les catégories disponibles
            categories = await client.get_job_categories()
            print(f"Catégories disponibles: {len(categories)}")
    else:
        print("France Travail API non configuré")


async def example_linkedin_specific():
    """Exemple spécifique à LinkedIn."""
    print("\n=== Exemple: LinkedIn ===")
    
    if is_api_configured('linkedin'):
        config = get_api_config('linkedin')
        client = LinkedInAPIClient(**config)
        
        async with client:
            jobs = await client.search_jobs(
                keywords='product manager',
                location='France',
                limit=10,
                sort_by='DD',  # Date Descending
                job_type='F',  # Full-time
                experience_level='mid_level'
            )
            
            print(f"Trouvé {len(jobs)} offres sur LinkedIn")
    else:
        print("LinkedIn API non configuré")


async def example_error_handling():
    """Exemple de gestion d'erreurs."""
    print("\n=== Exemple: Gestion d'erreurs ===")
    
    try:
        # Tentative avec des paramètres invalides
        config = get_api_config('indeed')
        client = IndeedAPIClient(**config)
        
        async with client:
            jobs = await client.search_jobs(
                keywords='',  # Mots-clés vides
                location='',  # Localisation vide
                limit=1000   # Limite trop élevée
            )
            
    except Exception as e:
        print(f"Erreur capturée: {e}")


async def main():
    """Fonction principale pour exécuter tous les exemples."""
    print("Démarrage des exemples d'utilisation des clients API...")
    
    # Configure le logging
    logging.basicConfig(level=logging.INFO)
    
    try:
        await example_search_single_api()
        await example_search_multiple_apis()
        await example_get_job_details()
        await example_france_travail_specific()
        await example_linkedin_specific()
        await example_error_handling()
        
    except Exception as e:
        logger.error(f"Erreur lors de l'exécution des exemples: {e}")
        
    print("\nExemples terminés!")


if __name__ == "__main__":
    asyncio.run(main())