"""Classe de base pour tous les scrapers."""

import asyncio
import random
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Union
from urllib.parse import urljoin, urlparse
from dataclasses import dataclass
from datetime import datetime

import aiohttp
import requests
from fake_useragent import UserAgent
from loguru import logger

from app.core.config import settings
from app.models.job_offer import JobOffer, ScrapingSession


@dataclass
class ScrapingResult:
    """Résultat d'une session de scraping."""
    success: bool
    offers_found: int
    new_offers: int
    duplicates: int
    errors: int
    duration: float
    error_message: Optional[str] = None


class BaseScraper(ABC):
    """Classe de base pour tous les scrapers."""
    
    def __init__(self, site_name: str):
        self.site_name = site_name
        self.session_id = None
        self.user_agent = UserAgent()
        self.session = None
        self.proxies = settings.proxy_list_parsed
        self.current_proxy_index = 0
        
        # Configuration optimisée pour RPi
        self.delay_min = settings.scraping_delay_min
        self.delay_max = settings.scraping_delay_max
        self.timeout = settings.scraping_timeout
        self.retry_times = settings.scraping_retry_times
        
    async def __aenter__(self):
        """Context manager entry."""
        await self._setup_session()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self._close_session()
        
    async def _setup_session(self):
        """Configure la session HTTP."""
        connector = aiohttp.TCPConnector(
            limit=settings.scraping_concurrent_requests,
            limit_per_host=2,
            ttl_dns_cache=300,
            use_dns_cache=True,
        )
        
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers=self._get_headers(),
        )
        
    async def _close_session(self):
        """Ferme la session HTTP."""
        if self.session:
            await self.session.close()
            
    def _get_headers(self) -> Dict[str, str]:
        """Génère les headers HTTP."""
        headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        if settings.user_agent_rotation:
            headers['User-Agent'] = self.user_agent.random
        else:
            headers['User-Agent'] = 'Mozilla/5.0 (X11; Linux armv7l) AppleWebKit/537.36'
            
        return headers
        
    def _get_proxy(self) -> Optional[str]:
        """Récupère un proxy aléatoire."""
        if not self.proxies:
            return None
            
        proxy = self.proxies[self.current_proxy_index]
        self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxies)
        return proxy
        
    async def _make_request(self, url: str, **kwargs) -> Optional[aiohttp.ClientResponse]:
        """Effectue une requête HTTP avec retry et gestion d'erreurs."""
        for attempt in range(self.retry_times):
            try:
                # Délai aléatoire pour éviter la détection
                if attempt > 0:
                    delay = random.uniform(self.delay_min * 2, self.delay_max * 2)
                    await asyncio.sleep(delay)
                    
                # Configuration de la requête
                request_kwargs = {
                    'headers': self._get_headers(),
                    'timeout': aiohttp.ClientTimeout(total=self.timeout),
                }
                
                # Ajout du proxy si disponible
                proxy = self._get_proxy()
                if proxy:
                    request_kwargs['proxy'] = proxy
                    
                # Merge avec les kwargs fournis
                request_kwargs.update(kwargs)
                
                # Requête
                async with self.session.get(url, **request_kwargs) as response:
                    if response.status == 200:
                        return response
                    elif response.status == 429:  # Rate limited
                        wait_time = 2 ** attempt
                        logger.warning(f"Rate limited, waiting {wait_time}s")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.warning(f"HTTP {response.status} for {url}")
                        
            except asyncio.TimeoutError:
                logger.warning(f"Timeout for {url} (attempt {attempt + 1})")
            except Exception as e:
                logger.warning(f"Error for {url}: {e} (attempt {attempt + 1})")
                
        logger.error(f"Failed to fetch {url} after {self.retry_times} attempts")
        return None
        
    async def _delay(self):
        """Applique un délai aléatoire entre les requêtes."""
        delay = random.uniform(self.delay_min, self.delay_max)
        await asyncio.sleep(delay)
        
    def _clean_text(self, text: str) -> str:
        """Nettoie le texte extrait."""
        if not text:
            return ""
            
        # Supprime les espaces multiples et les caractères de contrôle
        text = " ".join(text.split())
        
        # Supprime les caractères non imprimables
        text = "".join(char for char in text if char.isprintable() or char.isspace())
        
        return text.strip()
        
    def _extract_salary(self, text: str) -> tuple[Optional[float], Optional[float]]:
        """Extrait le salaire min/max d'un texte."""
        if not text:
            return None, None
            
        import re
        
        # Patterns pour différents formats de salaire
        patterns = [
            r'(\d+(?:\s?\d+)*)\s*€?\s*(?:à|jusqu\'à|max|maximum)\s*(\d+(?:\s?\d+)*)\s*€?',
            r'(\d+(?:\s?\d+)*)\s*€?\s*-\s*(\d+(?:\s?\d+)*)\s*€?',
            r'de\s*(\d+(?:\s?\d+)*)\s*€?\s*à\s*(\d+(?:\s?\d+)*)\s*€?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    min_sal = float(match.group(1).replace(' ', ''))
                    max_sal = float(match.group(2).replace(' ', ''))
                    return min_sal, max_sal
                except ValueError:
                    continue
                    
        # Recherche d'un salaire unique
        single_pattern = r'(\d+(?:\s?\d+)*)\s*€'
        match = re.search(single_pattern, text)
        if match:
            try:
                salary = float(match.group(1).replace(' ', ''))
                return salary, salary
            except ValueError:
                pass
                
        return None, None
        
    def _extract_location_info(self, location: str) -> Dict[str, str]:
        """Extrait les informations de localisation."""
        if not location:
            return {}
            
        location = self._clean_text(location)
        
        # Patterns pour extraire ville, région, code postal
        import re
        
        # Code postal français
        postal_match = re.search(r'\b(\d{5})\b', location)
        postal_code = postal_match.group(1) if postal_match else None
        
        # Télétravail
        remote_keywords = ['remote', 'télétravail', 'télé-travail', 'à distance', 'home office']
        is_remote = any(keyword.lower() in location.lower() for keyword in remote_keywords)
        
        return {
            'location': location,
            'postal_code': postal_code,
            'remote_work': is_remote,
        }
        
    @abstractmethod
    async def scrape_jobs(self, search_terms: List[str], **filters) -> ScrapingResult:
        """Scrape les offres d'emploi."""
        pass
        
    @abstractmethod
    def _parse_job_offer(self, raw_data: Dict[str, Any]) -> Optional[JobOffer]:
        """Parse une offre d'emploi depuis les données brutes."""
        pass
        
    async def start_session(self, search_terms: List[str], **filters) -> str:
        """Démarre une session de scraping."""
        # Créer une session en DB
        session = ScrapingSession(
            site_name=self.site_name,
            search_terms=search_terms,
            filters_applied=filters,
        )
        
        # TODO: Sauvegarder en DB
        self.session_id = str(session.id)
        
        logger.info(f"Started scraping session {self.session_id} for {self.site_name}")
        return self.session_id
        
    async def end_session(self, result: ScrapingResult):
        """Termine une session de scraping."""
        # TODO: Mettre à jour la session en DB
        logger.info(f"Ended scraping session {self.session_id}: {result}")
        
    def _is_duplicate(self, offer: JobOffer) -> bool:
        """Vérifie si une offre est un doublon."""
        # TODO: Implémenter la logique de déduplication
        return False