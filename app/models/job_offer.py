"""Modèle pour les offres d'emploi."""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, JSON, Index, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class JobOffer(Base):
    """Modèle principal pour les offres d'emploi."""
    
    __tablename__ = "job_offers"
    
    # Identifiants
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id = Column(String(255), nullable=False, index=True)  # ID du site source
    source_site = Column(String(50), nullable=False, index=True)  # indeed, linkedin, etc.
    
    # Informations de base
    title = Column(String(500), nullable=False, index=True)
    company_name = Column(String(255), nullable=True, index=True)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="SET NULL"), nullable=True, index=True)
    company_size = Column(String(50), nullable=True)
    company_industry = Column(String(100), nullable=True)
    
    # Localisation
    location = Column(String(255), nullable=True, index=True)
    city = Column(String(100), nullable=True, index=True)
    region = Column(String(100), nullable=True, index=True)
    postal_code = Column(String(10), nullable=True, index=True)
    country = Column(String(50), default="France", index=True)
    remote_work = Column(Boolean, default=False, index=True)
    
    # Détails du poste
    job_type = Column(String(50), nullable=True, index=True)  # CDI, CDD, Stage, etc.
    contract_type = Column(String(50), nullable=True, index=True)  # Temps plein, temps partiel
    experience_level = Column(String(50), nullable=True, index=True)  # Junior, Senior, etc.
    education_level = Column(String(50), nullable=True, index=True)
    
    # Rémunération
    salary_min = Column(Float, nullable=True, index=True)
    salary_max = Column(Float, nullable=True, index=True)
    salary_currency = Column(String(3), default="EUR")
    salary_period = Column(String(20), nullable=True)  # annuel, mensuel, horaire
    
    # Contenu
    description = Column(Text, nullable=True)
    requirements = Column(Text, nullable=True)
    benefits = Column(Text, nullable=True)
    skills_required = Column(JSON, nullable=True)  # Liste des compétences
    skills_optional = Column(JSON, nullable=True)
    
    # URLs et médias
    url = Column(String(1000), nullable=False, unique=True)
    company_logo_url = Column(String(1000), nullable=True)
    application_url = Column(String(1000), nullable=True)
    
    # Métadonnées
    published_date = Column(DateTime, nullable=True, index=True)
    application_deadline = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_scraped_at = Column(DateTime, default=datetime.utcnow)
    
    # Statut
    is_active = Column(Boolean, default=True, index=True)
    is_duplicate = Column(Boolean, default=False, index=True)
    duplicate_of = Column(UUID(as_uuid=True), nullable=True)
    
    # Données brutes du scraping
    raw_data = Column(JSON, nullable=True)
    
    # Relations
    applications = relationship("JobApplication", back_populates="job_offer")
    company = relationship("Company", back_populates="job_offers")
    
    # Index composites pour optimiser les requêtes
    __table_args__ = (
        Index('idx_source_external', 'source_site', 'external_id'),
        Index('idx_location_type', 'city', 'job_type'),
        Index('idx_salary_range', 'salary_min', 'salary_max'),
        Index('idx_published_active', 'published_date', 'is_active'),
    )
    
    def __repr__(self):
        return f"<JobOffer(id={self.id}, title='{self.title}', company='{self.company_name}')>"


class Company(Base):
    """Modèle pour les entreprises."""
    
    __tablename__ = "companies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True, index=True)
    industry = Column(String(100), nullable=True, index=True)
    size = Column(String(50), nullable=True)
    website = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    logo_url = Column(String(1000), nullable=True)
    
    # Adresse
    address = Column(String(500), nullable=True)
    city = Column(String(100), nullable=True, index=True)
    region = Column(String(100), nullable=True, index=True)
    postal_code = Column(String(10), nullable=True)
    country = Column(String(50), default="France")
    
    # Métadonnées
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_verified = Column(Boolean, default=False)
    
    # Relations
    job_offers = relationship("JobOffer", back_populates="company")
    
    def __repr__(self):
        return f"<Company(id={self.id}, name='{self.name}')>"


class JobApplication(Base):
    """Modèle pour les candidatures."""
    
    __tablename__ = "job_applications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_offer_id = Column(
        UUID(as_uuid=True),
        ForeignKey("job_offers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    # Informations candidat
    candidate_name = Column(String(255), nullable=True)
    candidate_email = Column(String(255), nullable=True, index=True)
    candidate_phone = Column(String(20), nullable=True)
    
    # Statut de candidature
    status = Column(String(50), default="applied", index=True)  # applied, reviewed, interviewed, rejected, hired
    application_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Métadonnées
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    job_offer = relationship("JobOffer", back_populates="applications")
    
    def __repr__(self):
        return f"<JobApplication(id={self.id}, job_offer_id={self.job_offer_id}, status='{self.status}')>"


class ScrapingSession(Base):
    """Modèle pour tracker les sessions de scraping."""
    
    __tablename__ = "scraping_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    site_name = Column(String(50), nullable=False, index=True)
    started_at = Column(DateTime, default=datetime.utcnow, index=True)
    finished_at = Column(DateTime, nullable=True)
    
    # Statistiques
    total_offers_found = Column(Integer, default=0)
    new_offers_saved = Column(Integer, default=0)
    duplicates_found = Column(Integer, default=0)
    errors_count = Column(Integer, default=0)
    
    # Configuration
    search_terms = Column(JSON, nullable=True)
    filters_applied = Column(JSON, nullable=True)
    
    # Statut
    status = Column(String(20), default="running", index=True)  # running, completed, failed
    error_message = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<ScrapingSession(id={self.id}, site='{self.site_name}', status='{self.status}')>"