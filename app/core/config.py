"""Configuration centralisée optimisée pour Raspberry Pi 3B+."""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import validator


class Settings(BaseSettings):
    """Configuration principale de l'application."""
    
    # Database
    database_url: str = "sqlite:///./data/jobhunter_dev.db"
    database_url_async: str = "sqlite+aiosqlite:///./data/jobhunter_dev.db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 2
    debug: bool = False
    
    # Scraping
    scraping_delay_min: int = 1
    scraping_delay_max: int = 3
    scraping_concurrent_requests: int = 2
    scraping_retry_times: int = 3
    scraping_timeout: int = 30
    
    # Proxies
    proxy_list: str = ""
    proxy_rotation: bool = True
    
    # User Agents
    user_agent_rotation: bool = True
    
    # Monitoring
    sentry_dsn: str = ""
    log_level: str = "INFO"
    prometheus_port: int = 9090
    
    # Sites spécifiques
    indeed_country: str = "fr"
    linkedin_email: str = ""
    linkedin_password: str = ""
    france_travail_api_key: str = ""
    
    # Raspberry Pi optimizations
    rpi_mode: bool = True
    low_memory_mode: bool = True
    max_workers: int = 2
    
    @validator('api_workers')
    def validate_workers(cls, v):
        """Limite le nombre de workers pour le RPi."""
        if v > 4:
            return 2
        return v
    
    @validator('scraping_concurrent_requests')
    def validate_concurrent_requests(cls, v):
        """Limite les requêtes concurrentes pour éviter la surcharge."""
        if v > 5:
            return 2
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
        return self.rpi_mode or os.path.exists('/proc/device-tree/model')
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Instance globale
settings = Settings()


def get_settings() -> Settings:
    """Retourne l'instance des paramètres."""
    return settings