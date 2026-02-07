"""
Configuration pour les clients API.

Ce module gère la configuration des différents clients API
en utilisant les variables d'environnement.
"""

import os
from typing import Dict, Any, Optional

from app.core.config import get_settings

settings = get_settings()


def get_indeed_config() -> Dict[str, Any]:
    """
    Retourne la configuration pour le client Indeed.
    
    Returns:
        Dict contenant la configuration Indeed
    """
    return {
        'publisher_id': os.getenv('INDEED_PUBLISHER_ID'),
        'country': os.getenv('INDEED_COUNTRY', 'fr'),
        'user_ip': os.getenv('INDEED_USER_IP'),
        'user_agent': os.getenv('INDEED_USER_AGENT'),
        'timeout': 30,
        'max_retries': 3,
        'rate_limit_delay': 1.0
    }


def get_linkedin_config() -> Dict[str, Any]:
    """
    Retourne la configuration pour le client LinkedIn.
    
    Returns:
        Dict contenant la configuration LinkedIn
    """
    return {
        'client_id': os.getenv('LINKEDIN_CLIENT_ID'),
        'client_secret': os.getenv('LINKEDIN_CLIENT_SECRET'),
        'access_token': os.getenv('LINKEDIN_ACCESS_TOKEN'),
        'timeout': 30,
        'max_retries': 3,
        'rate_limit_delay': 2.0  # LinkedIn est plus strict sur le rate limiting
    }


def get_france_travail_config() -> Dict[str, Any]:
    """
    Retourne la configuration pour le client France Travail.
    
    Returns:
        Dict contenant la configuration France Travail
    """
    return {
        'api_key': os.getenv('FRANCE_TRAVAIL_API_KEY'),
        'timeout': 30,
        'max_retries': 3,
        'rate_limit_delay': 1.5
    }


def get_api_config(api_name: str) -> Dict[str, Any]:
    """
    Retourne la configuration pour un client API spécifique.
    
    Args:
        api_name: Nom de l'API ('indeed', 'linkedin', 'france_travail')
        
    Returns:
        Dict contenant la configuration de l'API
        
    Raises:
        ValueError: Si l'API n'est pas supportée
    """
    configs = {
        'indeed': get_indeed_config,
        'linkedin': get_linkedin_config,
        'france_travail': get_france_travail_config
    }
    
    if api_name not in configs:
        raise ValueError(f"API non supportée: {api_name}")
        
    return configs[api_name]()


def is_api_configured(api_name: str) -> bool:
    """
    Vérifie si une API est correctement configurée.
    
    Args:
        api_name: Nom de l'API
        
    Returns:
        True si l'API est configurée, False sinon
    """
    try:
        config = get_api_config(api_name)
        
        if api_name == 'indeed':
            return bool(config.get('publisher_id'))
        elif api_name == 'linkedin':
            return bool(config.get('access_token') or (config.get('client_id') and config.get('client_secret')))
        elif api_name == 'france_travail':
            return bool(config.get('api_key'))
            
        return False
        
    except ValueError:
        return False


def get_available_apis() -> list[str]:
    """
    Retourne la liste des APIs configurées et disponibles.
    
    Returns:
        Liste des noms d'APIs disponibles
    """
    available_apis = []
    
    for api_name in ['indeed', 'linkedin', 'france_travail']:
        if is_api_configured(api_name):
            available_apis.append(api_name)
            
    return available_apis