"""
Gestionnaire des clients API.

Ce module fournit une interface unifiée pour gérer tous les clients API
et faciliter leur utilisation dans l'application.
"""

import logging
from typing import Dict, List, Any, Optional, Union

from .base import BaseAPIClient
from .indeed import IndeedAPIClient, IndeedGuestAPIClient
from .linkedin import LinkedInAPIClient, LinkedInGuestAPIClient
from .france_travail import FranceTravailAPIClient
from .config import get_api_config, is_api_configured, get_available_apis

logger = logging.getLogger(__name__)


class APIClientManager:
    """
    Gestionnaire centralisé des clients API.
    
    Cette classe permet de gérer facilement tous les clients API
    et de fournir une interface unifiée pour les recherches.
    """
    
    def __init__(self):
        """Initialise le gestionnaire des clients API."""
        self._clients: Dict[str, BaseAPIClient] = {}
        self._initialize_clients()
        
    def _initialize_clients(self):
        """Initialise les clients API disponibles."""
        # Client Indeed officiel
        if is_api_configured('indeed'):
            try:
                config = get_api_config('indeed')
                self._clients['indeed'] = IndeedAPIClient(**config)
                logger.info("Client Indeed API initialisé")
            except Exception as e:
                logger.error(f"Erreur lors de l'initialisation du client Indeed: {e}")
        else:
            # Fallback vers l'API Guest
            self._clients['indeed_guest'] = IndeedGuestAPIClient()
            logger.info("Client Indeed Guest API initialisé (fallback)")
            
        # Client LinkedIn officiel
        if is_api_configured('linkedin'):
            try:
                config = get_api_config('linkedin')
                self._clients['linkedin'] = LinkedInAPIClient(**config)
                logger.info("Client LinkedIn API initialisé")
            except Exception as e:
                logger.error(f"Erreur lors de l'initialisation du client LinkedIn: {e}")
        else:
            # Fallback vers l'API Guest
            self._clients['linkedin_guest'] = LinkedInGuestAPIClient()
            logger.info("Client LinkedIn Guest API initialisé (fallback)")
            
        # Client France Travail
        if is_api_configured('france_travail'):
            try:
                config = get_api_config('france_travail')
                self._clients['france_travail'] = FranceTravailAPIClient(**config)
                logger.info("Client France Travail API initialisé")
            except Exception as e:
                logger.error(f"Erreur lors de l'initialisation du client France Travail: {e}")
                
    def get_client(self, api_name: str) -> Optional[BaseAPIClient]:
        """
        Retourne un client API spécifique.
        
        Args:
            api_name: Nom de l'API
            
        Returns:
            Client API ou None si non disponible
        """
        return self._clients.get(api_name)
        
    def get_available_clients(self) -> List[str]:
        """
        Retourne la liste des clients API disponibles.
        
        Returns:
            Liste des noms de clients disponibles
        """
        return list(self._clients.keys())
        
    async def search_jobs_unified(
        self,
        keywords: str,
        location: Optional[str] = None,
        apis: Optional[List[str]] = None,
        limit_per_api: int = 25,
        **kwargs
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Recherche des offres sur plusieurs APIs simultanément.
        
        Args:
            keywords: Mots-clés de recherche
            location: Localisation
            apis: Liste des APIs à utiliser (None = toutes disponibles)
            limit_per_api: Limite par API
            **kwargs: Paramètres supplémentaires
            
        Returns:
            Dict avec les résultats par API
        """
        if apis is None:
            apis = self.get_available_clients()
            
        results = {}
        
        for api_name in apis:
            client = self.get_client(api_name)
            if client:
                try:
                    logger.info(f"Recherche sur {api_name}...")
                    jobs = await client.search_jobs(
                        keywords=keywords,
                        location=location,
                        limit=limit_per_api,
                        **kwargs
                    )
                    results[api_name] = jobs
                    logger.info(f"Trouvé {len(jobs)} offres sur {api_name}")
                    
                except Exception as e:
                    logger.error(f"Erreur lors de la recherche sur {api_name}: {e}")
                    results[api_name] = []
            else:
                logger.warning(f"Client {api_name} non disponible")
                results[api_name] = []
                
        return results
        
    async def get_job_details_unified(
        self,
        job_id: str,
        api_name: str
    ) -> Dict[str, Any]:
        """
        Récupère les détails d'une offre depuis une API spécifique.
        
        Args:
            job_id: ID de l'offre
            api_name: Nom de l'API
            
        Returns:
            Détails de l'offre
        """
        client = self.get_client(api_name)
        if not client:
            logger.error(f"Client {api_name} non disponible")
            return {}
            
        try:
            return await client.get_job_details(job_id)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des détails sur {api_name}: {e}")
            return {}
            
    async def close_all(self):
        """Ferme tous les clients API."""
        for client in self._clients.values():
            if hasattr(client, 'close'):
                await client.close()
                
    async def __aenter__(self):
        """Context manager entry."""
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.close_all()


# Instance globale du gestionnaire
api_manager = APIClientManager()