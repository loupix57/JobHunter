"""Configuration des tests avec fixtures communes."""

import asyncio
import os
import tempfile
from pathlib import Path
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db, get_async_db
from app.core.config_dev import Settings


@pytest.fixture(scope="session")
def event_loop():
    """Crée un event loop pour les tests asynchrones."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def test_settings():
    """Configuration de test avec SQLite en mémoire."""
    # Crée un fichier temporaire pour la DB de test
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "test_jobhunter.db")
    
    settings = Settings()
    settings.database_url = f"sqlite:///{db_path}"
    settings.database_url_async = f"sqlite+aiosqlite:///{db_path}"
    settings.debug = True
    settings.scraping_delay_min = 0.1  # Tests plus rapides
    settings.scraping_delay_max = 0.2
    settings.scraping_concurrent_requests = 1
    settings.scraping_retry_times = 1
    settings.scraping_timeout = 10
    
    return settings


@pytest.fixture(scope="session")
def test_engine(test_settings):
    """Engine de test synchrone."""
    engine = create_engine(
        test_settings.database_url,
        echo=test_settings.debug,
        pool_pre_ping=True,
    )
    return engine


@pytest.fixture(scope="session")
def test_async_engine(test_settings):
    """Engine de test asynchrone."""
    engine = create_async_engine(
        test_settings.database_url_async,
        echo=test_settings.debug,
    )
    return engine


@pytest.fixture(scope="session")
def test_session_factory(test_engine):
    """Factory pour les sessions de test."""
    return sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session")
def test_async_session_factory(test_async_engine):
    """Factory pour les sessions asynchrones de test."""
    return sessionmaker(
        test_async_engine, class_=AsyncSession, expire_on_commit=False
    )


@pytest.fixture(scope="function")
def db_session(test_engine, test_session_factory):
    """Session de base de données pour les tests."""
    # Crée les tables
    Base.metadata.create_all(bind=test_engine)
    
    # Crée une session
    session = test_session_factory()
    
    yield session
    
    # Nettoie après le test
    session.close()
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
async def async_db_session(test_async_engine, test_async_session_factory):
    """Session asynchrone de base de données pour les tests."""
    # Crée les tables
    async with test_async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Crée une session
    async with test_async_session_factory() as session:
        yield session
    
    # Nettoie après le test
    async with test_async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def test_search_params():
    """Paramètres de test pour le scraping."""
    return {
        "search_terms": ["développeur informatique", "programmeur", "analyste"],
        "location": "Metz",
        "max_pages": 2,  # Limite pour les tests
        "contract_type": "CDI",
        "experience": "junior",
    }


@pytest.fixture
def mock_job_offer_data():
    """Données d'exemple pour une offre d'emploi."""
    return {
        "title": "Développeur Python",
        "company_name": "TechCorp Metz",
        "location": "Metz, Moselle",
        "city": "Metz",
        "region": "Grand Est",
        "postal_code": "57000",
        "description": "Développement d'applications Python",
        "url": "https://example.com/job/123",
        "salary_min": 35000.0,
        "salary_max": 45000.0,
        "job_type": "CDI",
        "contract_type": "Temps plein",
        "experience_level": "Junior",
        "published_date": "2024-01-15T10:00:00",
        "source_site": "indeed",
        "external_id": "test_123",
    }