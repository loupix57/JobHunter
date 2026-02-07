"""Script simple pour tester les scrapers."""

import asyncio
import sys
from pathlib import Path

# Ajoute le répertoire racine au path Python
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

from app.scrapers.manager import ScrapingManager
from app.scrapers.base import ScrapingResult


async def test_scrapers_basic():
    """Test basique des scrapers."""
    print("=== Test basique des scrapers ===")
    print("Configuration: Metz + Informatique")
    print()
    
    manager = ScrapingManager()
    
    # Paramètres de test
    search_terms = ["développeur informatique", "programmeur"]
    filters = {
        "location": "Metz",
        "max_pages": 1,  # Limite pour les tests
        "contract_type": "CDI"
    }
    
    print(f"Termes de recherche: {search_terms}")
    print(f"Filtres: {filters}")
    print()
    
    # Test avec un seul scraper d'abord
    print("Test avec Indeed...")
    try:
        results = await manager.scrape_specific_sites(["indeed"], search_terms, **filters)
        
        for site_name, result in results.items():
            print(f"  {site_name}: {result}")
            
    except Exception as e:
        print(f"  Erreur avec Indeed: {e}")
    
    print()
    print("Test terminé!")


if __name__ == "__main__":
    asyncio.run(test_scrapers_basic())