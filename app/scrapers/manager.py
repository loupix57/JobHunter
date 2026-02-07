"""Gestionnaire central des scrapers."""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime

from loguru import logger

from app.scrapers.base import BaseScraper, ScrapingResult
from app.scrapers.indeed import IndeedScraper
from app.scrapers.hellowork import HelloWorkScraper
from app.scrapers.linkedin import LinkedInScraper
from app.scrapers.france_travail import FranceTravailScraper
from app.scrapers.actual import ActualScraper
from app.core.config import settings


class ScrapingManager:
    """Gestionnaire central pour orchestrer tous les scrapers."""
    
    def __init__(self):
        self.scrapers = {
            'indeed': IndeedScraper,
            'hellowork': HelloWorkScraper,
            'linkedin': LinkedInScraper,
            'france_travail': FranceTravailScraper,
            'actual': ActualScraper,
        }
        
    async def scrape_all_sites(self, search_terms: List[str], **filters) -> Dict[str, ScrapingResult]:
        """Scrape tous les sites configurés."""
        results = {}
        
        # Limite le nombre de workers pour RPi
        max_workers = settings.max_workers if settings.is_rpi_mode else len(self.scrapers)
        
        # Crée les tâches de scraping
        tasks = []
        for site_name, scraper_class in self.scrapers.items():
            task = self._scrape_site(scraper_class, search_terms, **filters)
            tasks.append((site_name, task))
            
        # Exécute les tâches avec limitation de concurrence
        semaphore = asyncio.Semaphore(max_workers)
        
        async def run_with_semaphore(site_name, task):
            async with semaphore:
                return site_name, await task
                
        # Lance toutes les tâches
        completed_tasks = await asyncio.gather(
            *[run_with_semaphore(site_name, task) for site_name, task in tasks],
            return_exceptions=True
        )
        
        # Traite les résultats
        for result in completed_tasks:
            if isinstance(result, Exception):
                logger.error(f"Error in scraping task: {result}")
                continue
                
            site_name, scraping_result = result
            results[site_name] = scraping_result
            
        return results
        
    async def scrape_specific_sites(self, site_names: List[str], search_terms: List[str], **filters) -> Dict[str, ScrapingResult]:
        """Scrape des sites spécifiques."""
        results = {}
        
        for site_name in site_names:
            if site_name not in self.scrapers:
                logger.warning(f"Unknown scraper: {site_name}")
                continue
                
            scraper_class = self.scrapers[site_name]
            site_name, result = await self._scrape_site(scraper_class, search_terms, **filters)
            results[site_name] = result
            
        return results
        
    async def _scrape_site(self, scraper_class, search_terms: List[str], **filters) -> tuple[str, ScrapingResult]:
        """Scrape un site spécifique."""
        site_name = scraper_class().site_name
        
        try:
            logger.info(f"Starting scraping for {site_name}")
            
            async with scraper_class() as scraper:
                result = await scraper.scrape_jobs(search_terms, **filters)
                
            logger.info(f"Completed scraping for {site_name}: {result}")
            return site_name, result
            
        except Exception as e:
            logger.error(f"Error scraping {site_name}: {e}")
            return site_name, ScrapingResult(
                success=False,
                offers_found=0,
                new_offers=0,
                duplicates=0,
                errors=1,
                duration=0,
                error_message=str(e)
            )
            
    def get_available_scrapers(self) -> List[str]:
        """Retourne la liste des scrapers disponibles."""
        return list(self.scrapers.keys())
        
    def get_scraper_info(self, site_name: str) -> Optional[Dict[str, Any]]:
        """Retourne les informations sur un scraper."""
        if site_name not in self.scrapers:
            return None
            
        scraper = self.scrapers[site_name]()
        
        return {
            'name': scraper.site_name,
            'base_url': getattr(scraper, 'base_url', ''),
            'search_url': getattr(scraper, 'search_url', ''),
            'supported_filters': self._get_supported_filters(scraper),
        }
        
    def _get_supported_filters(self, scraper) -> List[str]:
        """Retourne les filtres supportés par un scraper."""
        # Filtres communs supportés par tous les scrapers
        common_filters = [
            'location', 'max_pages', 'contract_type', 'experience', 'salary'
        ]
        
        # Filtres spécifiques selon le site
        site_specific = {
            'indeed': ['sort', 'days', 'remote'],
            'hellowork': ['distance'],
            'linkedin': ['time_filter', 'job_type'],
            'france_travail': ['radius'],
            'actual': ['radius'],
        }
        
        site_name = scraper.site_name
        specific_filters = site_specific.get(site_name, [])
        
        return common_filters + specific_filters


# Instance globale
scraping_manager = ScrapingManager()