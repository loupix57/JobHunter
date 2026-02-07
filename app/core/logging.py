"""Configuration du système de logging optimisé pour RPi."""

import sys
from loguru import logger
from app.core.config import settings


def setup_logging():
    """Configure le système de logging."""
    # Supprime le handler par défaut
    logger.remove()
    
    # Configuration pour RPi (limite la taille des logs)
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    # Log vers console
    logger.add(
        sys.stdout,
        format=log_format,
        level=settings.log_level,
        colorize=True,
        backtrace=True,
        diagnose=True,
    )
    
    # Log vers fichier (rotation pour économiser l'espace)
    logger.add(
        "logs/jobhunter.log",
        format=log_format,
        level=settings.log_level,
        rotation="10 MB",  # Rotation à 10MB pour RPi
        retention="7 days",  # Garde 7 jours
        compression="zip",  # Compression pour économiser l'espace
        backtrace=True,
        diagnose=True,
    )
    
    # Log d'erreurs séparé
    logger.add(
        "logs/errors.log",
        format=log_format,
        level="ERROR",
        rotation="5 MB",
        retention="30 days",
        compression="zip",
        backtrace=True,
        diagnose=True,
    )
    
    # Log de scraping séparé
    logger.add(
        "logs/scraping.log",
        format=log_format,
        level="INFO",
        rotation="20 MB",
        retention="3 days",
        compression="zip",
        filter=lambda record: "scraping" in record["name"].lower(),
    )


# Initialise le logging
setup_logging()