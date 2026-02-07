"""Configuration pour la version de développement avec SQLite."""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import validator


class Settings(BaseSettings):
    """Configuration principale de l'application pour le développement."""
    
    # Database - SQLite pour le dev
    database_url: str = "sqlite:///./data/jobhunter_dev.db"
    database_url_async: str = "sqlite+aiosqlite:///./data/jobhunter_dev.db"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 1
    debug: bool = True
    
    # Scraping
    scraping_delay_min: int = 1
    scraping_delay_max: int = 3
    scraping_concurrent_requests: int = 1
    scraping_retry_times: int = 3
    scraping_timeout: int = 30
    
    # Proxies
    proxy_list: str = ""
    proxy_rotation: bool = False
    
    # User Agents
    user_agent_rotation: bool = True
    
    # Monitoring
    sentry_dsn: str = ""
    log_level: str = "DEBUG"
    prometheus_port: int = 9090
    
    # Sites spécifiques
    indeed_country: str = "fr"
    linkedin_email: str = ""
    linkedin_password: str = ""
    france_travail_api_key: str = ""
    
    # Mode développement
    rpi_mode: bool = False
    low_memory_mode: bool = False
    max_workers: int = 1
    
    # Mode dev - désactive les fonctionnalités avancées
    dev_mode: bool = True
    use_celery: bool = False
    use_redis: bool = False
    
    @validator('api_workers')
    def validate_workers(cls, v):
        """Limite le nombre de workers pour le dev."""
        if v > 2:
            return 1
        return v
    
    @validator('scraping_concurrent_requests')
    def validate_concurrent_requests(cls, v):
        """Limite les requêtes concurrentes pour le dev."""
        if v > 2:
            return 1
        return v
    
    @property
    def proxy_list_parsed(self) -> List[str]:
        """Parse la liste des proxies."""
        if not self.proxy_list:
            return []
        return [proxy.strip() for proxy in self.proxy_list.split(',') if proxy.strip()]
    
    @property
    def is_rpi_mode(self) -> bool:
        """Vérifie si on est en mode Raspberry Pi."""
        return False  # Toujours false en mode dev
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Instance globale
settings = Settings()