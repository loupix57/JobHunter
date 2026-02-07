"""
Client API pour France Travail (Pôle Emploi).

Ce client utilise l'API France Travail pour rechercher des offres d'emploi.
L'API est gratuite mais nécessite une clé API.
"""

import logging
from typing import Any, Dict, List, Optional

from .base import BaseAPIClient, APIError

logger = logging.getLogger(__name__)


class FranceTravailAPIClient(BaseAPIClient):
    """Client pour l'API France Travail."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        **kwargs
    ):
        """
        Initialise le client France Travail.
        
        Args:
            api_key: Clé API France Travail
            **kwargs: Arguments supplémentaires pour BaseAPIClient
        """
        super().__init__(
            base_url='https://api.francetravail.io',
            api_key=api_key,
            **kwargs
        )
        
    def _get_auth_headers(self) -> Dict[str, str]:
        """Retourne les headers d'authentification France Travail."""
        return {
            'Authorization': f'Bearer {self.api_key}'
        }
        
    async def search_jobs(
        self,
        keywords: str,
        location: Optional[str] = None,
        limit: int = 150,
        start: int = 0,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Recherche des offres d'emploi sur France Travail.
        
        Args:
            keywords: Mots-clés de recherche
            location: Localisation (code postal, ville, département)
            limit: Nombre de résultats (max 150)
            start: Index de début pour la pagination
            **kwargs: Paramètres supplémentaires:
                - contract_type: Type de contrat ('CDI', 'CDD', 'INTERIM', etc.)
                - experience_level: Niveau d'expérience ('D', 'E', 'S', 'M')
                - qualification_level: Niveau de qualification ('1', '2', '3', '4', '5')
                - salary_min: Salaire minimum
                - salary_max: Salaire maximum
                - publication_date: Date de publication ('1', '3', '7', '15', '30')
                - department: Code département
                - region: Code région
                
        Returns:
            Liste des offres d'emploi
        """
        if not self.api_key:
            raise APIError("Clé API France Travail requise")
            
        params = {
            'motsCles': keywords,
            'lieux': location or '',
            'range': f'{start}-{start + limit - 1}',
            'typeContrat': kwargs.get('contract_type', ''),
            'niveauExperience': kwargs.get('experience_level', ''),
            'niveauQualification': kwargs.get('qualification_level', ''),
            'salaireMin': kwargs.get('salary_min', ''),
            'salaireMax': kwargs.get('salary_max', ''),
            'dureePublication': kwargs.get('publication_date', ''),
            'departement': kwargs.get('department', ''),
            'region': kwargs.get('region', '')
        }
        
        # Supprime les paramètres vides
        params = {k: v for k, v in params.items() if v is not None and v != ''}
        
        try:
            response = await self.get('/partenaire/offresdemploi/v2/offres/search', params=params)
            
            # Vérifie les erreurs dans la réponse
            if 'error' in response:
                raise APIError(f"Erreur France Travail API: {response['error']}")
                
            return response.get('resultats', [])
            
        except APIError as e:
            logger.error(f"Erreur lors de la recherche France Travail: {e}")
            return []
            
    async def get_job_details(self, job_id: str) -> Dict[str, Any]:
        """
        Récupère les détails d'une offre France Travail.
        
        Args:
            job_id: ID de l'offre
            
        Returns:
            Détails de l'offre
        """
        if not self.api_key:
            raise APIError("Clé API France Travail requise")
            
        try:
            response = await self.get(f'/partenaire/offresdemploi/v2/offres/{job_id}')
            
            # Vérifie les erreurs dans la réponse
            if 'error' in response:
                raise APIError(f"Erreur France Travail API: {response['error']}")
                
            return response
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des détails France Travail: {e}")
            return {}
            
    async def get_company_jobs(
        self,
        company_name: str,
        location: Optional[str] = None,
        limit: int = 150,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Recherche les offres d'une entreprise spécifique.
        
        Args:
            company_name: Nom de l'entreprise
            location: Localisation
            limit: Nombre de résultats
            **kwargs: Paramètres supplémentaires
            
        Returns:
            Liste des offres de l'entreprise
        """
        return await self.search_jobs(
            keywords=f'entreprise:{company_name}',
            location=location,
            limit=limit,
            **kwargs
        )
        
    async def get_job_categories(self) -> List[Dict[str, Any]]:
        """
        Récupère les catégories d'emploi disponibles.
        
        Returns:
            Liste des catégories
        """
        try:
            response = await self.get('/partenaire/offresdemploi/v2/referentiel/romes')
            return response.get('resultats', [])
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des catégories: {e}")
            return []
            
    async def get_geographic_data(self) -> Dict[str, Any]:
        """
        Récupère les données géographiques (départements, régions).
        
        Returns:
            Données géographiques
        """
        try:
            response = await self.get('/partenaire/offresdemploi/v2/referentiel/geographie')
            return response.get('resultats', {})
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des données géographiques: {e}")
            return {}
            
    async def get_contract_types(self) -> List[Dict[str, Any]]:
        """
        Récupère les types de contrats disponibles.
        
        Returns:
            Liste des types de contrats
        """
        try:
            response = await self.get('/partenaire/offresdemploi/v2/referentiel/typesContrat')
            return response.get('resultats', [])
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des types de contrats: {e}")
            return []