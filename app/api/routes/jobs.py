"""Routes pour les offres d'emploi."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.job_offer import JobOffer
from app.services.deduplication import DeduplicationService
from app.services.data_cleaning import DataCleaningService

router = APIRouter()


@router.get("/jobs")
async def get_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    location: Optional[str] = None,
    job_type: Optional[str] = None,
    company: Optional[str] = None,
    salary_min: Optional[float] = None,
    salary_max: Optional[float] = None,
    remote: Optional[bool] = None,
    days: Optional[int] = None,
    sort_by: str = Query("created_at", regex="^(created_at|published_date|salary_min|title)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    db: Session = Depends(get_db)
):
    """Récupère la liste des offres d'emploi."""
    
    # Construction de la requête
    query = db.query(JobOffer).filter(JobOffer.is_active == True)
    
    # Filtres
    if search:
        query = query.filter(
            or_(
                JobOffer.title.ilike(f"%{search}%"),
                JobOffer.description.ilike(f"%{search}%"),
                JobOffer.company_name.ilike(f"%{search}%")
            )
        )
    
    if location:
        query = query.filter(JobOffer.location.ilike(f"%{location}%"))
    
    if job_type:
        query = query.filter(JobOffer.job_type == job_type)
    
    if company:
        query = query.filter(JobOffer.company_name.ilike(f"%{company}%"))
    
    if salary_min:
        query = query.filter(JobOffer.salary_min >= salary_min)
    
    if salary_max:
        query = query.filter(JobOffer.salary_max <= salary_max)
    
    if remote is not None:
        query = query.filter(JobOffer.remote_work == remote)
    
    if days:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        query = query.filter(JobOffer.published_date >= cutoff_date)
    
    # Tri
    if sort_order == "desc":
        query = query.order_by(desc(getattr(JobOffer, sort_by)))
    else:
        query = query.order_by(asc(getattr(JobOffer, sort_by)))
    
    # Pagination
    total = query.count()
    jobs = query.offset(skip).limit(limit).all()
    
    return {
        "jobs": jobs,
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_more": skip + limit < total
    }


@router.get("/jobs/{job_id}")
async def get_job(job_id: str, db: Session = Depends(get_db)):
    """Récupère une offre d'emploi par son ID."""
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job offer not found")
    
    return job


@router.get("/jobs/stats")
async def get_job_stats(db: Session = Depends(get_db)):
    """Récupère les statistiques des offres d'emploi."""
    total_jobs = db.query(JobOffer).count()
    active_jobs = db.query(JobOffer).filter(JobOffer.is_active == True).count()
    duplicates = db.query(JobOffer).filter(JobOffer.is_duplicate == True).count()
    
    # Par type de contrat
    job_types = db.query(JobOffer.job_type, db.func.count(JobOffer.id)).group_by(JobOffer.job_type).all()
    
    # Par site source
    sources = db.query(JobOffer.source_site, db.func.count(JobOffer.id)).group_by(JobOffer.source_site).all()
    
    # Offres récentes (dernières 24h)
    recent_cutoff = datetime.utcnow() - timedelta(hours=24)
    recent_jobs = db.query(JobOffer).filter(JobOffer.created_at >= recent_cutoff).count()
    
    return {
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "duplicates": duplicates,
        "recent_jobs": recent_jobs,
        "job_types": dict(job_types),
        "sources": dict(sources)
    }


@router.get("/jobs/search/suggestions")
async def get_search_suggestions(
    q: str = Query(..., min_length=2),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Récupère des suggestions de recherche."""
    
    # Suggestions de titres
    title_suggestions = db.query(JobOffer.title).filter(
        JobOffer.title.ilike(f"%{q}%"),
        JobOffer.is_active == True
    ).distinct().limit(limit).all()
    
    # Suggestions de localisations
    location_suggestions = db.query(JobOffer.location).filter(
        JobOffer.location.ilike(f"%{q}%"),
        JobOffer.is_active == True
    ).distinct().limit(limit).all()
    
    # Suggestions d'entreprises
    company_suggestions = db.query(JobOffer.company_name).filter(
        JobOffer.company_name.ilike(f"%{q}%"),
        JobOffer.is_active == True
    ).distinct().limit(limit).all()
    
    return {
        "titles": [s[0] for s in title_suggestions],
        "locations": [s[0] for s in location_suggestions],
        "companies": [s[0] for s in company_suggestions]
    }


@router.post("/jobs/{job_id}/duplicate")
async def mark_as_duplicate(job_id: str, db: Session = Depends(get_db)):
    """Marque une offre comme doublon."""
    job = db.query(JobOffer).filter(JobOffer.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job offer not found")
    
    job.is_duplicate = True
    db.commit()
    
    return {"message": "Job marked as duplicate"}


@router.delete("/jobs/{job_id}/duplicate")
async def unmark_duplicate(job_id: str, db: Session = Depends(get_db)):
    """Retire le marquage de doublon."""
    deduplication_service = DeduplicationService()
    success = deduplication_service.restore_duplicate(job_id, db)
    
    if not success:
        raise HTTPException(status_code=404, detail="Job not found or not marked as duplicate")
    
    return {"message": "Duplicate marking removed"}


@router.get("/jobs/duplicates")
async def get_duplicates(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Récupère les offres marquées comme doublons."""
    duplicates = db.query(JobOffer).filter(
        JobOffer.is_duplicate == True
    ).offset(skip).limit(limit).all()
    
    total = db.query(JobOffer).filter(JobOffer.is_duplicate == True).count()
    
    return {
        "duplicates": duplicates,
        "total": total,
        "skip": skip,
        "limit": limit
    }