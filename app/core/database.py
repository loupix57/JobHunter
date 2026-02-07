"""Configuration de la base de données avec optimisations RPi."""

from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from app.core.config import settings

# Configuration optimisée pour RPi
engine_kwargs = {
    "pool_pre_ping": True,
    "pool_recycle": 300,
    "echo": settings.debug,
}

# Mode basse mémoire pour RPi
if settings.low_memory_mode:
    # Avec SQLite + StaticPool, ne pas définir pool_size / max_overflow
    engine_kwargs.update({
        "poolclass": StaticPool,
    })

# Engine synchrone
engine = create_engine(settings.database_url, **engine_kwargs)

# Engine asynchrone
async_engine = create_async_engine(
    settings.database_url_async,
    **engine_kwargs
)

# Sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
AsyncSessionLocal = sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)

# Base pour les modèles
Base = declarative_base()

# Métadonnées
metadata = MetaData()


def get_db() -> Session:
    """Dependency pour obtenir une session DB synchrone."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_async_db() -> AsyncSession:
    """Dependency pour obtenir une session DB asynchrone."""
    async with AsyncSessionLocal() as session:
        yield session


def create_tables():
    """Crée toutes les tables."""
    Base.metadata.create_all(bind=engine)


async def create_tables_async():
    """Crée toutes les tables de manière asynchrone."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)