"""Planificateur de tâches avec Celery Beat."""

from celery import Celery
from celery.schedules import crontab
from app.tasks.celery_app import celery_app
from app.core.config import settings


# Configuration du planificateur
celery_app.conf.beat_schedule = {
    # Scraping quotidien à 6h du matin
    'daily-scraping': {
        'task': 'app.tasks.scraping.scheduled_scraping_task',
        'schedule': crontab(hour=6, minute=0),
        'args': (['développeur', 'ingénieur', 'data scientist', 'devops'],),
        'kwargs': {
            'location': 'France',
            'max_pages': 5,
            'days': 1
        }
    },
    
    # Scraping des intérims à 8h du matin
    'daily-interim-scraping': {
        'task': 'app.tasks.scraping.scrape_specific_sites_task',
        'schedule': crontab(hour=8, minute=0),
        'args': (['actual'], ['intérim', 'temporaire', 'mission']),
        'kwargs': {
            'location': 'France',
            'max_pages': 3
        }
    },
    
    # Nettoyage quotidien à 2h du matin
    'daily-cleanup': {
        'task': 'app.tasks.cleanup.cleanup_old_data_task',
        'schedule': crontab(hour=2, minute=0),
    },
    
    # Déduplication quotidienne à 3h du matin
    'daily-deduplication': {
        'task': 'app.tasks.cleanup.deduplicate_offers_task',
        'schedule': crontab(hour=3, minute=0),
    },
    
    # Mise à jour du statut des offres à 4h du matin
    'daily-status-update': {
        'task': 'app.tasks.cleanup.update_offer_status_task',
        'schedule': crontab(hour=4, minute=0),
    },
    
    # Nettoyage des données brutes hebdomadaire (dimanche à 1h)
    'weekly-raw-data-cleanup': {
        'task': 'app.tasks.cleanup.cleanup_raw_data_task',
        'schedule': crontab(hour=1, minute=0, day_of_week=0),
    },
}

# Configuration du timezone
celery_app.conf.timezone = 'Europe/Paris'

# Désactive le planificateur en mode debug
if settings.debug:
    celery_app.conf.beat_schedule = {}