"""Service de nettoyage des données."""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import re
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from loguru import logger

from app.models.job_offer import JobOffer, ScrapingSession
from app.core.database import SessionLocal


class DataCleaningService:
    """Service pour le nettoyage et la validation des données."""
    
    def __init__(self):
        self.min_title_length = 10
        self.max_title_length = 500
        self.min_description_length = 50
        self.max_description_length = 10000
        
    def clean_offer_data(self, offer: JobOffer) -> JobOffer:
        """Nettoie les données d'une offre d'emploi."""
        # Nettoie le titre
        offer.title = self._clean_text(offer.title)
        
        # Nettoie la description
        if offer.description:
            offer.description = self._clean_text(offer.description)
            
        # Nettoie le nom de l'entreprise
        if offer.company_name:
            offer.company_name = self._clean_text(offer.company_name)
            
        # Nettoie la localisation
        if offer.location:
            offer.location = self._clean_text(offer.location)
            
        # Nettoie les compétences
        if offer.skills_required:
            offer.skills_required = self._clean_skills_list(offer.skills_required)
            
        # Nettoie l'URL
        if offer.url:
            offer.url = self._clean_url(offer.url)
            
        return offer
        
    def validate_offer(self, offer: JobOffer) -> List[str]:
        """Valide une offre d'emploi et retourne les erreurs."""
        errors = []
        
        # Vérifie le titre
        if not offer.title or len(offer.title) < self.min_title_length:
            errors.append(f"Titre trop court (min {self.min_title_length} caractères)")
        elif len(offer.title) > self.max_title_length:
            errors.append(f"Titre trop long (max {self.max_title_length} caractères)")
            
        # Vérifie la description
        if offer.description and len(offer.description) < self.min_description_length:
            errors.append(f"Description trop courte (min {self.min_description_length} caractères)")
        elif offer.description and len(offer.description) > self.max_description_length:
            errors.append(f"Description trop longue (max {self.max_description_length} caractères)")
            
        # Vérifie l'URL
        if not offer.url or not self._is_valid_url(offer.url):
            errors.append("URL invalide")
            
        # Vérifie le salaire
        if offer.salary_min and offer.salary_max:
            if offer.salary_min > offer.salary_max:
                errors.append("Salaire minimum supérieur au maximum")
                
        # Vérifie la date de publication
        if offer.published_date and offer.published_date > datetime.utcnow():
            errors.append("Date de publication dans le futur")
            
        return errors
        
    def clean_old_data(self, db: Session, days: int = 30) -> Dict[str, int]:
        """Nettoie les anciennes données."""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Supprime les offres inactives anciennes
        old_offers = db.query(JobOffer).filter(
            and_(
                JobOffer.is_active == False,
                JobOffer.updated_at < cutoff_date
            )
        ).all()
        
        deleted_offers = len(old_offers)
        for offer in old_offers:
            db.delete(offer)
            
        # Supprime les sessions de scraping anciennes
        old_sessions = db.query(ScrapingSession).filter(
            ScrapingSession.started_at < cutoff_date
        ).all()
        
        deleted_sessions = len(old_sessions)
        for session in old_sessions:
            db.delete(session)
            
        # Nettoie les données brutes anciennes
        offers_with_raw_data = db.query(JobOffer).filter(
            and_(
                JobOffer.raw_data.isnot(None),
                JobOffer.created_at < cutoff_date
            )
        ).all()
        
        cleaned_raw_data = 0
        for offer in offers_with_raw_data:
            offer.raw_data = None
            cleaned_raw_data += 1
            
        db.commit()
        
        logger.info(f"Data cleaning completed: {deleted_offers} offers, {deleted_sessions} sessions, {cleaned_raw_data} raw data cleaned")
        
        return {
            'deleted_offers': deleted_offers,
            'deleted_sessions': deleted_sessions,
            'cleaned_raw_data': cleaned_raw_data
        }
        
    def update_offer_status(self, db: Session, days: int = 7) -> int:
        """Met à jour le statut des offres non mises à jour."""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        old_offers = db.query(JobOffer).filter(
            and_(
                JobOffer.is_active == True,
                JobOffer.last_scraped_at < cutoff_date
            )
        ).all()
        
        updated_count = 0
        for offer in old_offers:
            offer.is_active = False
            updated_count += 1
            
        db.commit()
        
        logger.info(f"Updated {updated_count} offers to inactive status")
        return updated_count
        
    def get_data_quality_stats(self, db: Session) -> Dict[str, Any]:
        """Récupère les statistiques de qualité des données."""
        total_offers = db.query(JobOffer).count()
        active_offers = db.query(JobOffer).filter(JobOffer.is_active == True).count()
        duplicates = db.query(JobOffer).filter(JobOffer.is_duplicate == True).count()
        
        # Offres avec données manquantes
        offers_without_company = db.query(JobOffer).filter(
            or_(JobOffer.company_name.is_(None), JobOffer.company_name == '')
        ).count()
        
        offers_without_description = db.query(JobOffer).filter(
            or_(JobOffer.description.is_(None), JobOffer.description == '')
        ).count()
        
        offers_without_salary = db.query(JobOffer).filter(
            and_(JobOffer.salary_min.is_(None), JobOffer.salary_max.is_(None))
        ).count()
        
        # Offres récentes (dernières 24h)
        recent_cutoff = datetime.utcnow() - timedelta(hours=24)
        recent_offers = db.query(JobOffer).filter(
            JobOffer.created_at >= recent_cutoff
        ).count()
        
        return {
            'total_offers': total_offers,
            'active_offers': active_offers,
            'duplicates': duplicates,
            'offers_without_company': offers_without_company,
            'offers_without_description': offers_without_description,
            'offers_without_salary': offers_without_salary,
            'recent_offers': recent_offers,
            'data_quality_score': self._calculate_quality_score(
                total_offers, offers_without_company, offers_without_description, offers_without_salary
            )
        }
        
    def _clean_text(self, text: str) -> str:
        """Nettoie un texte."""
        if not text:
            return ""
            
        # Supprime les espaces multiples
        text = re.sub(r'\s+', ' ', text)
        
        # Supprime les caractères de contrôle
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        
        # Supprime les balises HTML
        text = re.sub(r'<[^>]+>', '', text)
        
        return text.strip()
        
    def _clean_skills_list(self, skills: List[str]) -> List[str]:
        """Nettoie une liste de compétences."""
        if not skills:
            return []
            
        cleaned_skills = []
        for skill in skills:
            if skill and isinstance(skill, str):
                cleaned_skill = self._clean_text(skill)
                if cleaned_skill and len(cleaned_skill) > 2:
                    cleaned_skills.append(cleaned_skill)
                    
        return list(set(cleaned_skills))  # Supprime les doublons
        
    def _clean_url(self, url: str) -> str:
        """Nettoie une URL."""
        if not url:
            return ""
            
        # Supprime les paramètres de tracking
        url = re.sub(r'[?&](utm_[^&]*|gclid|fbclid|ref)=[^&]*', '', url)
        
        # Supprime les fragments
        url = url.split('#')[0]
        
        return url.strip()
        
    def _is_valid_url(self, url: str) -> bool:
        """Vérifie si une URL est valide."""
        if not url:
            return False
            
        pattern = re.compile(
            r'^https?://'  # http:// ou https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domaine
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
            r'(?::\d+)?'  # port optionnel
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
            
        return pattern.match(url) is not None
        
    def _calculate_quality_score(self, total: int, no_company: int, no_description: int, no_salary: int) -> float:
        """Calcule un score de qualité des données."""
        if total == 0:
            return 0.0
            
        # Score basé sur la complétude des données
        completeness = 1.0 - (no_company + no_description + no_salary) / (total * 3)
        
        # Score basé sur la présence de données essentielles
        essential_data = total - no_company - no_description
        essential_score = essential_data / total if total > 0 else 0
        
        # Score final (moyenne pondérée)
        return (completeness * 0.6 + essential_score * 0.4) * 100