"""
Module pour les clients API externes.

Ce module contient les clients pour accéder aux APIs des plateformes d'emploi
comme Indeed, LinkedIn, France Travail, etc.
"""

from .base import BaseAPIClient, APIError
from .indeed import IndeedAPIClient, IndeedGuestAPIClient
from .linkedin import LinkedInAPIClient, LinkedInGuestAPIClient
from .france_travail import FranceTravailAPIClient
from .config import get_api_config, is_api_configured, get_available_apis
from .manager import APIClientManager, api_manager

__all__ = [
    'BaseAPIClient',
    'APIError',
    'IndeedAPIClient',
    'IndeedGuestAPIClient',
    'LinkedInAPIClient',
    'LinkedInGuestAPIClient',
    'FranceTravailAPIClient',
    'get_api_config',
    'is_api_configured',
    'get_available_apis',
    'APIClientManager',
    'api_manager'
]