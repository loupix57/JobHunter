"""Service de déduplication des offres d'emploi."""

from typing import List, Tuple, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from fuzzywuzzy import fuzz, process
from loguru import logger

from app.models.job_offer import JobOffer
from app.core.database import SessionLocal


class DeduplicationService:
    """Service pour la déduplication des offres d'emploi."""
    
    def __init__(self):
        self.title_threshold = 80  # Seuil de similarité pour le titre
        self.company_threshold = 70  # Seuil de similarité pour l'entreprise
        self.location_threshold = 60  # Seuil de similarité pour la localisation
        
    def find_duplicates(self, offer: JobOffer, db: Session) -> List[JobOffer]:
        """Trouve les offres similaires à une offre donnée."""
        # Recherche des offres similaires
        similar_offers = db.query(JobOffer).filter(
            and_(
                JobOffer.id != offer.id,
                JobOffer.is_duplicate == False,
                JobOffer.source_site != offer.source_site,  # Pas de doublons du même site
                JobOffer.is_active == True
            )
        ).all()
        
        duplicates = []
        
        for candidate in similar_offers:
            if self._are_offers_similar(offer, candidate):
                duplicates.append(candidate)
                
        return duplicates
        
    def deduplicate_offers(self, db: Session) -> Tuple[int, int]:
        """Déduplique toutes les offres actives."""
        # Récupère toutes les offres actives non dédupliquées
        offers = db.query(JobOffer).filter(
            and_(
                JobOffer.is_active == True,
                JobOffer.is_duplicate == False
            )
        ).order_by(JobOffer.created_at.desc()).all()
        
        processed = 0
        duplicates_found = 0
        
        for offer in offers:
            if offer.is_duplicate:
                continue
                
            duplicates = self.find_duplicates(offer, db)
            
            if duplicates:
                # Marque les doublons
                for duplicate in duplicates:
                    duplicate.is_duplicate = True
                    duplicate.duplicate_of = offer.id
                    duplicates_found += 1
                    
                logger.info(f"Found {len(duplicates)} duplicates for offer: {offer.title}")
                
            processed += 1
            
        db.commit()
        
        logger.info(f"Deduplication completed: {processed} offers processed, {duplicates_found} duplicates found")
        return processed, duplicates_found
        
    def _are_offers_similar(self, offer1: JobOffer, offer2: JobOffer) -> bool:
        """Vérifie si deux offres sont similaires."""
        # Vérifie le titre
        title_similarity = fuzz.ratio(offer1.title.lower(), offer2.title.lower())
        if title_similarity < self.title_threshold:
            return False
            
        # Vérifie l'entreprise si disponible
        if offer1.company_name and offer2.company_name:
            company_similarity = fuzz.ratio(offer1.company_name.lower(), offer2.company_name.lower())
            if company_similarity < self.company_threshold:
                return False
                
        # Vérifie la localisation si disponible
        if offer1.location and offer2.location:
            location_similarity = fuzz.ratio(offer1.location.lower(), offer2.location.lower())
            if location_similarity < self.location_threshold:
                return False
                
        # Vérifie le type de contrat
        if offer1.job_type and offer2.job_type:
            if offer1.job_type != offer2.job_type:
                return False
                
        # Vérifie la différence de salaire (max 20%)
        if offer1.salary_min and offer2.salary_min:
            salary_diff = abs(offer1.salary_min - offer2.salary_min) / max(offer1.salary_min, offer2.salary_min)
            if salary_diff > 0.2:
                return False
                
        return True
        
    def merge_offers(self, primary_offer: JobOffer, duplicate_offers: List[JobOffer], db: Session) -> JobOffer:
        """Fusionne plusieurs offres en une seule."""
        # Met à jour l'offre principale avec les meilleures informations
        for duplicate in duplicate_offers:
            # Met à jour la description si plus longue
            if duplicate.description and len(duplicate.description) > len(primary_offer.description or ""):
                primary_offer.description = duplicate.description
                
            # Met à jour les compétences
            if duplicate.skills_required:
                if not primary_offer.skills_required:
                    primary_offer.skills_required = []
                primary_offer.skills_required.extend(duplicate.skills_required)
                primary_offer.skills_required = list(set(primary_offer.skills_required))
                
            # Met à jour le salaire si plus élevé
            if duplicate.salary_min and (not primary_offer.salary_min or duplicate.salary_min > primary_offer.salary_min):
                primary_offer.salary_min = duplicate.salary_min
            if duplicate.salary_max and (not primary_offer.salary_max or duplicate.salary_max > primary_offer.salary_max):
                primary_offer.salary_max = duplicate.salary_max
                
            # Met à jour la date de publication si plus récente
            if duplicate.published_date and (not primary_offer.published_date or duplicate.published_date > primary_offer.published_date):
                primary_offer.published_date = duplicate.published_date
                
        # Supprime les offres dupliquées
        for duplicate in duplicate_offers:
            db.delete(duplicate)
            
        db.commit()
        
        logger.info(f"Merged {len(duplicate_offers)} offers into primary offer: {primary_offer.title}")
        return primary_offer
        
    def get_duplicate_groups(self, db: Session) -> List[List[JobOffer]]:
        """Récupère les groupes d'offres dupliquées."""
        # Récupère toutes les offres dupliquées
        duplicates = db.query(JobOffer).filter(
            JobOffer.is_duplicate == True
        ).all()
        
        # Groupe par offre principale
        groups = {}
        for duplicate in duplicates:
            if duplicate.duplicate_of not in groups:
                groups[duplicate.duplicate_of] = []
            groups[duplicate.duplicate_of].append(duplicate)
            
        return list(groups.values())
        
    def restore_duplicate(self, offer_id: str, db: Session) -> bool:
        """Restaure une offre marquée comme doublon."""
        offer = db.query(JobOffer).filter(JobOffer.id == offer_id).first()
        
        if not offer or not offer.is_duplicate:
            return False
            
        offer.is_duplicate = False
        offer.duplicate_of = None
        db.commit()
        
        logger.info(f"Restored duplicate offer: {offer.title}")
        return True