"""
Client API pour Indeed.

Ce client utilise l'API Indeed Publisher pour rechercher des offres d'emploi.
Note: L'API Indeed Sponsored Jobs est maintenant payante (3$ par appel depuis octobre 2024).
L'API Publisher reste gratuite mais avec des limitations.
"""

import logging
from typing import Any, Dict, List, Optional, Union
from urllib.parse import urlencode

from .base import BaseAPIClient, APIError

logger = logging.getLogger(__name__)


class IndeedAPIClient(BaseAPIClient):
    """
    Client pour l'API Indeed Publisher.
    
    Cette API permet de rechercher des offres d'emploi sur Indeed.
    Nécessite un Publisher ID obtenu via le programme Indeed Publisher.
    """
    
    def __init__(
        self,
        publisher_id: Optional[str] = None,
        country: str = 'fr',
        user_ip: Optional[str] = None,
        user_agent: Optional[str] = None,
        **kwargs
    ):
        """
        Initialise le client Indeed.
        
        Args:
            publisher_id: ID du publisher Indeed (obligatoire)
            country: Code pays (fr, us, gb, de, etc.)
            user_ip: IP de l'utilisateur (recommandé)
            user_agent: User agent (recommandé)
            **kwargs: Arguments supplémentaires pour BaseAPIClient
        """
        super().__init__(
            base_url='https://api.indeed.com',
            **kwargs
        )
        self.publisher_id = publisher_id
        self.country = country
        self.user_ip = user_ip
        self.user_agent = user_agent
        
        if not self.publisher_id:
            logger.warning("Publisher ID manquant - certaines fonctionnalités peuvent ne pas fonctionner")
        
    def _get_auth_headers(self) -> Dict[str, str]:
        """Pas d'authentification par header pour l'API Publisher."""
        return {}
        
    async def search_jobs(
        self,
        keywords: str,
        location: Optional[str] = None,
        limit: int = 25,
        start: int = 0,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Recherche des offres d'emploi sur Indeed avec critères avancés.
        
        Args:
            keywords: Mots-clés de recherche (obligatoire)
            location: Localisation (ville, région, code postal, département)
            limit: Nombre de résultats (max 25 par défaut)
            start: Index de début pour la pagination (0, 25, 50, etc.)
            
        **kwargs - Critères de recherche avancés:
        
        Tri et organisation:
            - sort: 'date' (défaut), 'relevance' - Tri des résultats
            - radius: Rayon de recherche en km (défaut: 25, max: 100)
            
        Type d'emploi et contrat:
            - job_type: Type d'emploi ('fulltime', 'parttime', 'contract', 'internship', 'temporary')
            - employment_type: Type de contrat ('F'=CDI, 'P'=CDD, 'C'=Contract, 'T'=Temporary, 'V'=Volunteer, 'I'=Internship, 'O'=Other)
            
        Filtres temporels:
            - fromage: Âge des offres en jours ('1', '3', '7', '14', '30')
            - filter: Filtre de duplication (0=désactivé, 1=activé)
            
        Filtres salariaux:
            - salary: Filtre salaire ('salary'=avec salaire, 'hourly'=à l'heure)
            - salary_min: Salaire minimum
            - salary_max: Salaire maximum
            
        Niveau d'expérience:
            - experience_level: Niveau ('entry_level', 'mid_level', 'senior_level', 'executive')
            - explvl: Code niveau ('1'=Entry, '2'=Mid, '3'=Senior, '4'=Executive)
            
        Entreprise et localisation:
            - company: Nom de l'entreprise (exact ou partiel)
            - latlong: Inclure coordonnées GPS (0=non, 1=oui)
            - channel: Canal de recherche (optionnel)
            
        Filtres géographiques:
            - department: Code département (pour la France)
            - region: Code région
            - city: Ville spécifique
            
        Filtres de contenu:
            - industry: Secteur d'activité
            - job_function: Fonction métier
            - education_level: Niveau d'éducation requis
            
        Paramètres techniques:
            - user_ip: IP de l'utilisateur (recommandé)
            - user_agent: User agent (recommandé)
            - hl: Langue de l'interface ('fr', 'en', etc.)
            - v: Version de l'API (défaut: 2)
                
        Returns:
            Liste des offres d'emploi avec métadonnées complètes
        """
        if not self.publisher_id:
            raise APIError("Publisher ID requis pour utiliser l'API Indeed")
            
        # Paramètres de base
        params = {
            'publisher': self.publisher_id,
            'q': keywords,
            'l': location or '',
            'sort': kwargs.get('sort', 'date'),
            'radius': min(kwargs.get('radius', 25), 100),  # Max 100km
            'start': start,
            'limit': min(limit, 25),  # Limite max de 25
            'co': self.country,
            'v': kwargs.get('v', '2'),  # Version API
            'hl': kwargs.get('hl', 'fr')  # Langue
        }
        
        # Filtres de type d'emploi
        if kwargs.get('job_type'):
            params['st'] = kwargs['job_type']
        if kwargs.get('employment_type'):
            params['jt'] = kwargs['employment_type']
            
        # Filtres temporels
        if kwargs.get('fromage'):
            params['fromage'] = kwargs['fromage']
        if kwargs.get('filter') is not None:
            params['filter'] = kwargs['filter']
            
        # Filtres salariaux
        if kwargs.get('salary'):
            params['salary'] = kwargs['salary']
        if kwargs.get('salary_min'):
            params['salaryMin'] = kwargs['salary_min']
        if kwargs.get('salary_max'):
            params['salaryMax'] = kwargs['salary_max']
            
        # Niveau d'expérience
        if kwargs.get('experience_level'):
            params['explvl'] = kwargs['experience_level']
        elif kwargs.get('explvl'):
            params['explvl'] = kwargs['explvl']
            
        # Entreprise et géolocalisation
        if kwargs.get('company'):
            params['company'] = kwargs['company']
        if kwargs.get('latlong') is not None:
            params['latlong'] = kwargs['latlong']
        else:
            params['latlong'] = 1  # Par défaut, inclure les coordonnées
            
        # Filtres géographiques
        if kwargs.get('department'):
            params['department'] = kwargs['department']
        if kwargs.get('region'):
            params['region'] = kwargs['region']
        if kwargs.get('city'):
            params['city'] = kwargs['city']
            
        # Filtres de contenu
        if kwargs.get('industry'):
            params['industry'] = kwargs['industry']
        if kwargs.get('job_function'):
            params['jobFunction'] = kwargs['job_function']
        if kwargs.get('education_level'):
            params['educationLevel'] = kwargs['education_level']
            
        # Paramètres techniques
        if kwargs.get('channel'):
            params['chnl'] = kwargs['channel']
        if self.user_ip or kwargs.get('user_ip'):
            params['userip'] = self.user_ip or kwargs.get('user_ip')
        if self.user_agent or kwargs.get('user_agent'):
            params['useragent'] = self.user_agent or kwargs.get('user_agent')
            
        # Supprime les paramètres vides
        params = {k: v for k, v in params.items() if v is not None and v != ''}
        
        try:
            response = await self.get('/ads/apisearch', params=params)
            
            # Vérifie les erreurs dans la réponse
            if 'error' in response:
                raise APIError(f"Erreur Indeed API: {response['error']}")
                
            return response.get('results', [])
            
        except APIError as e:
            logger.error(f"Erreur lors de la recherche Indeed: {e}")
            return []
            
    async def get_job_details(self, job_id: str) -> Dict[str, Any]:
        """
        Récupère les détails d'une offre Indeed.
        
        Args:
            job_id: ID de l'offre (jobkey)
            
        Returns:
            Détails de l'offre
        """
        if not self.publisher_id:
            raise APIError("Publisher ID requis pour utiliser l'API Indeed")
            
        params = {
            'publisher': self.publisher_id,
            'jobkeys': job_id,
            'co': self.country,
            'userip': self.user_ip or '',
            'useragent': self.user_agent or ''
        }
        
        # Supprime les paramètres vides
        params = {k: v for k, v in params.items() if v is not None and v != ''}
        
        try:
            response = await self.get('/ads/apigetjobs', params=params)
            
            # Vérifie les erreurs dans la réponse
            if 'error' in response:
                raise APIError(f"Erreur Indeed API: {response['error']}")
                
            results = response.get('results', [])
            return results[0] if results else {}
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des détails Indeed: {e}")
            return {}
            
    async def get_company_jobs(
        self,
        company: str,
        location: Optional[str] = None,
        limit: int = 25,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Recherche les offres d'une entreprise spécifique.
        
        Args:
            company: Nom de l'entreprise
            location: Localisation
            limit: Nombre de résultats
            **kwargs: Paramètres supplémentaires
            
        Returns:
            Liste des offres de l'entreprise
        """
        return await self.search_jobs(
            keywords=f'company:{company}',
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
            response = await self.get('/ads/apicategories', params={'co': self.country})
            return response.get('categories', [])
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des catégories: {e}")
            return []
            
    async def get_salary_data(
        self,
        job_title: str,
        location: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Récupère les données de salaire pour un poste.
        
        Args:
            job_title: Titre du poste
            location: Localisation
            
        Returns:
            Données de salaire
        """
        params = {
            'publisher': self.publisher_id,
            'q': job_title,
            'l': location or '',
            'co': self.country
        }
        
        try:
            response = await self.get('/ads/apisalary', params=params)
            return response.get('salary', {})
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des salaires: {e}")
            return {}
            
    # Méthodes utilitaires pour les critères de recherche
    
    @staticmethod
    def get_employment_types() -> Dict[str, str]:
        """
        Retourne les types de contrats disponibles.
        
        Returns:
            Dict avec les codes et descriptions
        """
        return {
            'F': 'CDI (Full-time)',
            'P': 'CDD (Part-time)', 
            'C': 'Contract',
            'T': 'Temporary',
            'V': 'Volunteer',
            'I': 'Internship',
            'O': 'Other'
        }
        
    @staticmethod
    def get_experience_levels() -> Dict[str, str]:
        """
        Retourne les niveaux d'expérience disponibles.
        
        Returns:
            Dict avec les codes et descriptions
        """
        return {
            '1': 'Entry Level',
            '2': 'Mid Level', 
            '3': 'Senior Level',
            '4': 'Executive Level'
        }
        
    @staticmethod
    def get_job_types() -> Dict[str, str]:
        """
        Retourne les types d'emploi disponibles.
        
        Returns:
            Dict avec les codes et descriptions
        """
        return {
            'fulltime': 'Temps plein',
            'parttime': 'Temps partiel',
            'contract': 'Contrat',
            'internship': 'Stage',
            'temporary': 'Temporaire'
        }
        
    @staticmethod
    def get_sort_options() -> Dict[str, str]:
        """
        Retourne les options de tri disponibles.
        
        Returns:
            Dict avec les codes et descriptions
        """
        return {
            'date': 'Par date (plus récent)',
            'relevance': 'Par pertinence'
        }
        
    @staticmethod
    def get_age_filters() -> Dict[str, str]:
        """
        Retourne les filtres d'âge des offres.
        
        Returns:
            Dict avec les codes et descriptions
        """
        return {
            '1': '1 jour',
            '3': '3 jours',
            '7': '1 semaine',
            '14': '2 semaines',
            '30': '1 mois'
        }
        
    async def search_with_criteria(
        self,
        keywords: str,
        location: Optional[str] = None,
        employment_type: Optional[str] = None,
        experience_level: Optional[str] = None,
        job_type: Optional[str] = None,
        salary_min: Optional[int] = None,
        salary_max: Optional[int] = None,
        fromage: Optional[str] = None,
        company: Optional[str] = None,
        radius: int = 25,
        sort: str = 'date',
        limit: int = 25
    ) -> List[Dict[str, Any]]:
        """
        Recherche simplifiée avec critères courants.
        
        Args:
            keywords: Mots-clés de recherche
            location: Localisation
            employment_type: Type de contrat ('F', 'P', 'C', etc.)
            experience_level: Niveau d'expérience ('1', '2', '3', '4')
            job_type: Type d'emploi ('fulltime', 'parttime', etc.)
            salary_min: Salaire minimum
            salary_max: Salaire maximum
            fromage: Âge des offres ('1', '3', '7', '14', '30')
            company: Nom de l'entreprise
            radius: Rayon de recherche en km
            sort: Tri ('date' ou 'relevance')
            limit: Nombre de résultats
            
        Returns:
            Liste des offres d'emploi
        """
        return await self.search_jobs(
            keywords=keywords,
            location=location,
            limit=limit,
            employment_type=employment_type,
            experience_level=experience_level,
            job_type=job_type,
            salary_min=salary_min,
            salary_max=salary_max,
            fromage=fromage,
            company=company,
            radius=radius,
            sort=sort
        )


class IndeedGuestAPIClient(BaseAPIClient):
    """
    Client pour l'API Indeed Guest (non officielle).
    
    Cette API est utilisée par le site web Indeed et peut changer sans préavis.
    Utilisez avec précaution et respectez les conditions d'utilisation.
    """
    
    def __init__(self, country: str = 'fr', **kwargs):
        """
        Initialise le client Indeed Guest.
        
        Args:
            country: Code pays (fr, us, etc.)
            **kwargs: Arguments supplémentaires
        """
        super().__init__(
            base_url='https://www.indeed.com',
            **kwargs
        )
        self.country = country
        
    def _get_auth_headers(self) -> Dict[str, str]:
        """Pas d'authentification pour l'API Guest."""
        return {}
        
    async def search_jobs(
        self,
        keywords: str,
        location: Optional[str] = None,
        start: int = 0,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Recherche des offres via l'API Guest.
        
        Args:
            keywords: Mots-clés
            location: Localisation
            start: Index de début
            **kwargs: Paramètres supplémentaires
            
        Returns:
            Liste des offres
        """
        params = {
            'q': keywords,
            'l': location or '',
            'start': start,
            'sort': kwargs.get('sort', 'date'),
            'radius': kwargs.get('radius', 25),
            'fromage': kwargs.get('fromage', ''),
            'jt': kwargs.get('job_type', ''),
            'st': kwargs.get('salary_type', ''),
            'explvl': kwargs.get('experience_level', ''),
            'co': self.country
        }
        
        # Supprime les paramètres vides
        params = {k: v for k, v in params.items() if v is not None and v != ''}
        
        try:
            # Utilise l'endpoint de recherche Indeed
            response = await self.get('/jobs/search', params=params)
            
            # Parse la réponse HTML (nécessite du parsing HTML)
            # Cette partie devrait être implémentée selon la structure HTML d'Indeed
            return self._parse_search_results(response)
            
        except APIError as e:
            logger.error(f"Erreur lors de la recherche Indeed Guest: {e}")
            return []
            
    def _parse_search_results(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parse les résultats de recherche HTML.
        
        Args:
            html_content: Contenu HTML de la page
            
        Returns:
            Liste des offres parsées
        """
        # TODO: Implémenter le parsing HTML
        # Cette méthode devrait extraire les informations des offres
        # depuis le HTML retourné par Indeed
        logger.warning("Parsing HTML non implémenté pour Indeed Guest API")
        return []
        
    async def get_job_details(self, job_id: str) -> Dict[str, Any]:
        """
        Récupère les détails d'une offre via l'API Guest.
        
        Args:
            job_id: ID de l'offre
            
        Returns:
            Détails de l'offre
        """
        try:
            response = await self.get(f'/viewjob?jk={job_id}')
            return self._parse_job_details(response)
            
        except APIError as e:
            logger.error(f"Erreur lors de la récupération des détails: {e}")
            return {}
            
    def _parse_job_details(self, html_content: str) -> Dict[str, Any]:
        """
        Parse les détails d'une offre HTML.
        
        Args:
            html_content: Contenu HTML de la page
            
        Returns:
            Détails de l'offre parsés
        """
        # TODO: Implémenter le parsing HTML
        logger.warning("Parsing HTML non implémenté pour les détails Indeed")
        return {}