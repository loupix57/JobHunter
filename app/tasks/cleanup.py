"""Tâches de nettoyage et maintenance."""

from datetime import datetime, timedelta
from typing import List

from celery import current_task
from loguru import logger
from sqlalchemy import and_, or_

from app.tasks.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.job_offer import JobOffer, ScrapingSession


@celery_app.task(bind=True, name='cleanup.cleanup_old_data')
def cleanup_old_data_task(self):
    """Nettoie les anciennes données."""
    try:
        logger.info("Starting cleanup of old data")
        
        db = SessionLocal()
        
        # Supprime les offres inactives de plus de 30 jours
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_offers = db.query(JobOffer).filter(
            and_(
                JobOffer.is_active == False,
                JobOffer.updated_at < cutoff_date
            )
        ).all()
        
        deleted_offers = len(old_offers)
        for offer in old_offers:
            db.delete(offer)
            
        # Supprime les sessions de scraping de plus de 7 jours
        session_cutoff = datetime.utcnow() - timedelta(days=7)
        old_sessions = db.query(ScrapingSession).filter(
            ScrapingSession.started_at < session_cutoff
        ).all()
        
        deleted_sessions = len(old_sessions)
        for session in old_sessions:
            db.delete(session)
            
        db.commit()
        db.close()
        
        logger.info(f"Cleanup completed: {deleted_offers} offers, {deleted_sessions} sessions deleted")
        
        return {
            'deleted_offers': deleted_offers,
            'deleted_sessions': deleted_sessions,
            'status': 'completed'
        }
        
    except Exception as e:
        logger.error(f"Error in cleanup task: {e}")
        raise


@celery_app.task(bind=True, name='cleanup.deduplicate_offers')
def deduplicate_offers_task(self):
    """Déduplique les offres d'emploi."""
    try:
        logger.info("Starting deduplication of job offers")
        
        db = SessionLocal()
        
        # Trouve les offres potentielles à dédupliquer
        # (même titre, même entreprise, même localisation)
        offers = db.query(JobOffer).filter(
            JobOffer.is_duplicate == False
        ).all()
        
        duplicates_found = 0
        
        for i, offer1 in enumerate(offers):
            if offer1.is_duplicate:
                continue
                
            for offer2 in offers[i+1:]:
                if offer2.is_duplicate:
                    continue
                    
                # Vérifie si les offres sont similaires
                if self._are_offers_similar(offer1, offer2):
                    # Marque la deuxième offre comme doublon
                    offer2.is_duplicate = True
                    offer2.duplicate_of = offer1.id
                    duplicates_found += 1
                    
        db.commit()
        db.close()
        
        logger.info(f"Deduplication completed: {duplicates_found} duplicates found")
        
        return {
            'duplicates_found': duplicates_found,
            'status': 'completed'
        }
        
    except Exception as e:
        logger.error(f"Error in deduplication task: {e}")
        raise


@celery_app.task(bind=True, name='cleanup.update_offer_status')
def update_offer_status_task(self):
    """Met à jour le statut des offres."""
    try:
        logger.info("Starting update of offer status")
        
        db = SessionLocal()
        
        # Marque comme inactives les offres non mises à jour depuis 7 jours
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        old_offers = db.query(JobOffer).filter(
            and_(
                JobOffer.is_active == True,
                JobOffer.last_scraped_at < cutoff_date
            )
        ).all()
        
        updated_offers = 0
        for offer in old_offers:
            offer.is_active = False
            updated_offers += 1
            
        db.commit()
        db.close()
        
        logger.info(f"Offer status update completed: {updated_offers} offers marked as inactive")
        
        return {
            'updated_offers': updated_offers,
            'status': 'completed'
        }
        
    except Exception as e:
        logger.error(f"Error in update offer status task: {e}")
        raise


@celery_app.task(bind=True, name='cleanup.cleanup_raw_data')
def cleanup_raw_data_task(self):
    """Nettoie les données brutes pour économiser l'espace."""
    try:
        logger.info("Starting cleanup of raw data")
        
        db = SessionLocal()
        
        # Supprime les données brutes des offres de plus de 30 jours
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_offers = db.query(JobOffer).filter(
            and_(
                JobOffer.raw_data.isnot(None),
                JobOffer.created_at < cutoff_date
            )
        ).all()
        
        cleaned_offers = 0
        for offer in old_offers:
            offer.raw_data = None
            cleaned_offers += 1
            
        db.commit()
        db.close()
        
        logger.info(f"Raw data cleanup completed: {cleaned_offers} offers cleaned")
        
        return {
            'cleaned_offers': cleaned_offers,
            'status': 'completed'
        }
        
    except Exception as e:
        logger.error(f"Error in raw data cleanup task: {e}")
        raise


def _are_offers_similar(self, offer1: JobOffer, offer2: JobOffer) -> bool:
    """Vérifie si deux offres sont similaires."""
    from fuzzywuzzy import fuzz
    
    # Vérifie le titre (similarité > 80%)
    title_similarity = fuzz.ratio(offer1.title.lower(), offer2.title.lower())
    if title_similarity < 80:
        return False
        
    # Vérifie l'entreprise (similarité > 70%)
    if offer1.company_name and offer2.company_name:
        company_similarity = fuzz.ratio(offer1.company_name.lower(), offer2.company_name.lower())
        if company_similarity < 70:
            return False
            
    # Vérifie la localisation (similarité > 60%)
    if offer1.location and offer2.location:
        location_similarity = fuzz.ratio(offer1.location.lower(), offer2.location.lower())
        if location_similarity < 60:
            return False
            
    # Vérifie que les offres ne sont pas du même site
    if offer1.source_site == offer2.source_site:
        return False
        
    return True