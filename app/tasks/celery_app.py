"""Configuration Celery optimisée pour Raspberry Pi."""

from celery import Celery
from celery.signals import worker_init
from app.core.config import settings

# Configuration Celery optimisée pour RPi
celery_config = {
    'broker_url': settings.redis_url,
    'result_backend': settings.redis_url,
    'task_serializer': 'json',
    'accept_content': ['json'],
    'result_serializer': 'json',
    'timezone': 'Europe/Paris',
    'enable_utc': True,
    
    # Optimisations pour RPi
    'worker_prefetch_multiplier': 1,  # Évite la surcharge mémoire
    'task_acks_late': True,  # Ack seulement après traitement
    'worker_max_tasks_per_child': 50,  # Redémarre le worker après 50 tâches
    'worker_max_memory_per_child': 200000,  # 200MB max par worker
    
    # Configuration des tâches
    'task_routes': {
        'app.tasks.scraping.*': {'queue': 'scraping'},
        'app.tasks.cleanup.*': {'queue': 'cleanup'},
        'app.tasks.notification.*': {'queue': 'notification'},
    },
    
    # Retry configuration
    'task_default_retry_delay': 60,
    'task_max_retries': 3,
    
    # Monitoring
    'worker_send_task_events': True,
    'task_send_sent_event': True,
}

# Création de l'instance Celery
celery_app = Celery('jobhunter', **celery_config)

# Configuration des queues
celery_app.conf.task_routes = {
    'app.tasks.scraping.*': {'queue': 'scraping'},
    'app.tasks.cleanup.*': {'queue': 'cleanup'},
    'app.tasks.notification.*': {'queue': 'notification'},
}

# Configuration des workers pour RPi
if settings.is_rpi_mode:
    celery_app.conf.update(
        worker_concurrency=settings.max_workers,
        worker_pool='solo',  # Évite les problèmes de concurrence sur RPi
        worker_disable_rate_limits=True,
    )


@worker_init.connect
def init_worker(sender=None, **kwargs):
    """Initialise le worker Celery."""
    from app.core.logging import setup_logging
    setup_logging()
    
    logger.info("Celery worker initialized for JobHunter")