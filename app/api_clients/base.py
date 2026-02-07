"""
Classe de base pour tous les clients API.

Cette classe fournit les fonctionnalités communes à tous les clients API
comme la gestion des erreurs, le rate limiting, et l'authentification.
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from urllib.parse import urljoin

import aiohttp
from aiohttp import ClientSession, ClientTimeout

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class BaseAPIClient(ABC):
    """Classe de base pour tous les clients API."""
    
    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
        rate_limit_delay: float = 1.0
    ):
        """
        Initialise le client API.
        
        Args:
            base_url: URL de base de l'API
            api_key: Clé API (optionnelle)
            timeout: Timeout en secondes
            max_retries: Nombre maximum de tentatives
            rate_limit_delay: Délai entre les requêtes en secondes
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit_delay = rate_limit_delay
        self._session: Optional[ClientSession] = None
        
    async def __aenter__(self):
        """Context manager entry."""
        await self._create_session()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.close()
        
    async def _create_session(self):
        """Crée une session HTTP."""
        if self._session is None or self._session.closed:
            timeout = ClientTimeout(total=self.timeout)
            self._session = ClientSession(timeout=timeout)
            
    async def close(self):
        """Ferme la session HTTP."""
        if self._session and not self._session.closed:
            await self._session.close()
            
    def _get_headers(self) -> Dict[str, str]:
        """
        Retourne les headers par défaut.
        
        Returns:
            Dict contenant les headers
        """
        headers = {
            'User-Agent': 'JobHunter/1.0',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }
        
        if self.api_key:
            headers.update(self._get_auth_headers())
            
        return headers
        
    @abstractmethod
    def _get_auth_headers(self) -> Dict[str, str]:
        """
        Retourne les headers d'authentification.
        
        Returns:
            Dict contenant les headers d'auth
        """
        pass
        
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Effectue une requête HTTP.
        
        Args:
            method: Méthode HTTP (GET, POST, etc.)
            endpoint: Endpoint de l'API
            params: Paramètres de requête
            data: Données à envoyer
            headers: Headers supplémentaires
            
        Returns:
            Réponse JSON de l'API
            
        Raises:
            APIError: En cas d'erreur API
        """
        if not self._session or self._session.closed:
            await self._create_session()
            
        url = urljoin(self.base_url, endpoint.lstrip('/'))
        request_headers = self._get_headers()
        
        if headers:
            request_headers.update(headers)
            
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Requête {method} vers {url} (tentative {attempt + 1})")
                
                async with self._session.request(
                    method=method,
                    url=url,
                    params=params,
                    json=data,
                    headers=request_headers
                ) as response:
                    
                    # Rate limiting
                    if response.status == 429:
                        wait_time = self.rate_limit_delay * (2 ** attempt)
                        logger.warning(f"Rate limit atteint, attente de {wait_time}s")
                        await asyncio.sleep(wait_time)
                        continue
                        
                    response.raise_for_status()
                    result = await response.json()
                    
                    # Délai entre les requêtes
                    if self.rate_limit_delay > 0:
                        await asyncio.sleep(self.rate_limit_delay)
                        
                    return result
                    
            except aiohttp.ClientError as e:
                logger.error(f"Erreur client HTTP: {e}")
                if attempt == self.max_retries - 1:
                    raise APIError(f"Erreur de connexion: {e}")
                    
            except asyncio.TimeoutError:
                logger.error(f"Timeout sur {url}")
                if attempt == self.max_retries - 1:
                    raise APIError(f"Timeout sur {url}")
                    
            except Exception as e:
                logger.error(f"Erreur inattendue: {e}")
                if attempt == self.max_retries - 1:
                    raise APIError(f"Erreur inattendue: {e}")
                    
        raise APIError(f"Échec après {self.max_retries} tentatives")
        
    async def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Effectue une requête GET."""
        return await self._make_request('GET', endpoint, params=params)
        
    async def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Effectue une requête POST."""
        return await self._make_request('POST', endpoint, data=data)
        
    async def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Effectue une requête PUT."""
        return await self._make_request('PUT', endpoint, data=data)
        
    async def delete(self, endpoint: str) -> Dict[str, Any]:
        """Effectue une requête DELETE."""
        return await self._make_request('DELETE', endpoint)
        
    @abstractmethod
    async def search_jobs(
        self,
        keywords: str,
        location: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Recherche des offres d'emploi.
        
        Args:
            keywords: Mots-clés de recherche
            location: Localisation
            **kwargs: Paramètres supplémentaires
            
        Returns:
            Liste des offres d'emploi
        """
        pass
        
    @abstractmethod
    async def get_job_details(self, job_id: str) -> Dict[str, Any]:
        """
        Récupère les détails d'une offre d'emploi.
        
        Args:
            job_id: ID de l'offre
            
        Returns:
            Détails de l'offre
        """
        pass


class APIError(Exception):
    """Exception levée en cas d'erreur API."""
    pass