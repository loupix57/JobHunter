"""Tâches de scraping avec Celery."""

from typing import List, Dict, Any
from datetime import datetime, timedelta

from celery import current_task
from loguru import logger

from app.tasks.celery_app import celery_app
from app.scrapers.manager import scraping_manager
from app.core.database import SessionLocal
from app.models.job_offer import JobOffer, ScrapingSession


@celery_app.task(bind=True, name='scraping.scrape_all_sites')
def scrape_all_sites_task(self, search_terms: List[str], **filters):
    """Tâche pour scraper tous les sites."""
    try:
        logger.info(f"Starting scraping task {self.request.id}")
        
        # Met à jour le statut de la tâche
        self.update_state(
            state='PROGRESS',
            meta={'status': 'Starting scraping...', 'progress': 0}
        )
        
        # Lance le scraping
        results = await scraping_manager.scrape_all_sites(search_terms, **filters)
        
        # Calcule les statistiques
        total_offers = sum(r.offers_found for r in results.values())
        total_new = sum(r.new_offers for r in results.values())
        total_duplicates = sum(r.duplicates for r in results.values())
        total_errors = sum(r.errors for r in results.values())
        
        # Met à jour le statut final
        self.update_state(
            state='SUCCESS',
            meta={
                'status': 'Scraping completed',
                'progress': 100,
                'results': {
                    'total_offers': total_offers,
                    'new_offers': total_new,
                    'duplicates': total_duplicates,
                    'errors': total_errors,
                    'sites': {site: {
                        'offers_found': result.offers_found,
                        'new_offers': result.new_offers,
                        'duplicates': result.duplicates,
                        'errors': result.errors,
                        'duration': result.duration,
                        'success': result.success
                    } for site, result in results.items()}
                }
            }
        )
        
        logger.info(f"Scraping task {self.request.id} completed successfully")
        return results
        
    except Exception as e:
        logger.error(f"Error in scraping task {self.request.id}: {e}")
        self.update_state(
            state='FAILURE',
            meta={'status': f'Error: {str(e)}', 'progress': 0}
        )
        raise


@celery_app.task(bind=True, name='scraping.scrape_specific_sites')
def scrape_specific_sites_task(self, site_names: List[str], search_terms: List[str], **filters):
    """Tâche pour scraper des sites spécifiques."""
    try:
        logger.info(f"Starting specific scraping task {self.request.id} for sites: {site_names}")
        
        # Met à jour le statut de la tâche
        self.update_state(
            state='PROGRESS',
            meta={'status': 'Starting specific scraping...', 'progress': 0}
        )
        
        # Lance le scraping
        results = await scraping_manager.scrape_specific_sites(site_names, search_terms, **filters)
        
        # Calcule les statistiques
        total_offers = sum(r.offers_found for r in results.values())
        total_new = sum(r.new_offers for r in results.values())
        total_duplicates = sum(r.duplicates for r in results.values())
        total_errors = sum(r.errors for r in results.values())
        
        # Met à jour le statut final
        self.update_state(
            state='SUCCESS',
            meta={
                'status': 'Specific scraping completed',
                'progress': 100,
                'results': {
                    'total_offers': total_offers,
                    'new_offers': total_new,
                    'duplicates': total_duplicates,
                    'errors': total_errors,
                    'sites': {site: {
                        'offers_found': result.offers_found,
                        'new_offers': result.new_offers,
                        'duplicates': result.duplicates,
                        'errors': result.errors,
                        'duration': result.duration,
                        'success': result.success
                    } for site, result in results.items()}
                }
            }
        )
        
        logger.info(f"Specific scraping task {self.request.id} completed successfully")
        return results
        
    except Exception as e:
        logger.error(f"Error in specific scraping task {self.request.id}: {e}")
        self.update_state(
            state='FAILURE',
            meta={'status': f'Error: {str(e)}', 'progress': 0}
        )
        raise


@celery_app.task(bind=True, name='scraping.scheduled_scraping')
def scheduled_scraping_task(self, search_terms: List[str], **filters):
    """Tâche de scraping programmé."""
    try:
        logger.info(f"Starting scheduled scraping task {self.request.id}")
        
        # Lance le scraping
        results = await scrape_all_sites_task(search_terms, **filters)
        
        # Déclenche le nettoyage des données
        cleanup_old_data_task.delay()
        
        # Déclenche la déduplication
        deduplicate_offers_task.delay()
        
        logger.info(f"Scheduled scraping task {self.request.id} completed")
        return results
        
    except Exception as e:
        logger.error(f"Error in scheduled scraping task {self.request.id}: {e}")
        raise


@celery_app.task(name='scraping.get_task_status')
def get_task_status(task_id: str):
    """Récupère le statut d'une tâche."""
    from celery.result import AsyncResult
    
    result = AsyncResult(task_id)
    
    if result.state == 'PENDING':
        return {'status': 'PENDING', 'progress': 0}
    elif result.state == 'PROGRESS':
        return result.info
    elif result.state == 'SUCCESS':
        return result.info
    elif result.state == 'FAILURE':
        return {'status': 'FAILURE', 'error': str(result.info)}
    else:
        return {'status': result.state, 'progress': 0}