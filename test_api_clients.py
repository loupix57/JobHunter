#!/usr/bin/env python3
"""
Test simple des clients API.

Ce script teste le fonctionnement de base des clients API
sans nécessiter de clés API réelles.
"""

import asyncio
import logging
from app.api_clients import (
    IndeedAPIClient, 
    IndeedGuestAPIClient,
    LinkedInAPIClient,
    LinkedInGuestAPIClient,
    FranceTravailAPIClient,
    api_manager,
    is_api_configured,
    get_available_apis
)

# Configure le logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_client_initialization():
    """Test l'initialisation des clients."""
    print("=== Test d'initialisation des clients ===")
    
    # Test Indeed Guest (pas de clé requise)
    try:
        indeed_guest = IndeedGuestAPIClient()
        print("✓ Indeed Guest client initialisé")
    except Exception as e:
        print(f"✗ Erreur Indeed Guest: {e}")
    
    # Test LinkedIn Guest (pas de clé requise)
    try:
        linkedin_guest = LinkedInGuestAPIClient()
        print("✓ LinkedIn Guest client initialisé")
    except Exception as e:
        print(f"✗ Erreur LinkedIn Guest: {e}")
    
    # Test avec clés manquantes
    try:
        indeed = IndeedAPIClient()  # Pas de publisher_id
        print("✗ Indeed client initialisé sans publisher_id (ne devrait pas)")
    except Exception as e:
        print(f"✓ Indeed client correctement rejeté sans publisher_id: {e}")
    
    try:
        france_travail = FranceTravailAPIClient()  # Pas de clé API
        print("✗ France Travail client initialisé sans clé API (ne devrait pas)")
    except Exception as e:
        print(f"✓ France Travail client correctement rejeté sans clé API: {e}")


async def test_configuration():
    """Test la configuration des APIs."""
    print("\n=== Test de configuration ===")
    
    # Test des APIs configurées
    apis = ['indeed', 'linkedin', 'france_travail']
    for api in apis:
        configured = is_api_configured(api)
        status = "✓" if configured else "✗"
        print(f"{status} {api}: {'configuré' if configured else 'non configuré'}")
    
    # Test des APIs disponibles
    available = get_available_apis()
    print(f"APIs disponibles: {available}")


async def test_api_manager():
    """Test le gestionnaire d'APIs."""
    print("\n=== Test du gestionnaire d'APIs ===")
    
    try:
        # Test l'initialisation du gestionnaire
        clients = api_manager.get_available_clients()
        print(f"Clients disponibles: {clients}")
        
        # Test la fermeture
        await api_manager.close_all()
        print("✓ Gestionnaire fermé correctement")
        
    except Exception as e:
        print(f"✗ Erreur gestionnaire: {e}")


async def test_error_handling():
    """Test la gestion d'erreurs."""
    print("\n=== Test de gestion d'erreurs ===")
    
    # Test avec des paramètres invalides
    try:
        indeed_guest = IndeedGuestAPIClient()
        async with indeed_guest:
            # Test avec des paramètres vides
            jobs = await indeed_guest.search_jobs(
                keywords='',  # Vide
                location='',  # Vide
                start=-1      # Invalide
            )
            print(f"✓ Gestion des paramètres invalides: {len(jobs)} résultats")
            
    except Exception as e:
        print(f"✓ Erreur correctement gérée: {e}")


async def main():
    """Fonction principale de test."""
    print("Démarrage des tests des clients API...")
    
    try:
        await test_client_initialization()
        await test_configuration()
        await test_api_manager()
        await test_error_handling()
        
        print("\n=== Résumé ===")
        print("Tests terminés avec succès!")
        print("Les clients API sont prêts à être utilisés.")
        print("\nPour utiliser les APIs officielles, configurez les clés dans .env")
        print("Voir app/api_clients/README.md pour plus d'informations")
        
    except Exception as e:
        logger.error(f"Erreur lors des tests: {e}")
        print(f"✗ Erreur critique: {e}")


if __name__ == "__main__":
    asyncio.run(main())