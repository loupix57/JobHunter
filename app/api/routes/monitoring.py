"""Routes de monitoring et métriques."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import psutil

from app.core.database import get_db
from app.core.config import settings
from app.models.job_offer import JobOffer, ScrapingSession
from app.services.data_cleaning import DataCleaningService

router = APIRouter()


@router.get("/monitoring/metrics")
async def get_metrics(db: Session = Depends(get_db)):
    """Récupère les métriques de l'application."""
    
    # Métriques de base de données
    total_offers = db.query(JobOffer).count()
    active_offers = db.query(JobOffer).filter(JobOffer.is_active == True).count()
    duplicates = db.query(JobOffer).filter(JobOffer.is_duplicate == True).count()
    
    # Offres par site
    offers_by_site = db.query(
        JobOffer.source_site,
        db.func.count(JobOffer.id).label('count')
    ).group_by(JobOffer.source_site).all()
    
    # Offres récentes (dernières 24h)
    recent_cutoff = datetime.utcnow() - timedelta(hours=24)
    recent_offers = db.query(JobOffer).filter(
        JobOffer.created_at >= recent_cutoff
    ).count()
    
    # Sessions de scraping récentes
    recent_sessions = db.query(ScrapingSession).filter(
        ScrapingSession.started_at >= recent_cutoff
    ).count()
    
    # Métriques système
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Métriques de qualité des données
    cleaning_service = DataCleaningService()
    quality_stats = cleaning_service.get_data_quality_stats(db)
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "database": {
            "total_offers": total_offers,
            "active_offers": active_offers,
            "duplicates": duplicates,
            "recent_offers": recent_offers,
            "offers_by_site": dict(offers_by_site),
            "recent_sessions": recent_sessions
        },
        "system": {
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "disk_percent": disk.percent,
            "rpi_mode": settings.is_rpi_mode,
            "low_memory_mode": settings.low_memory_mode
        },
        "data_quality": quality_stats
    }


@router.get("/monitoring/performance")
async def get_performance_metrics():
    """Récupère les métriques de performance."""
    
    # Informations système détaillées
    cpu_count = psutil.cpu_count()
    cpu_freq = psutil.cpu_freq()
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Informations réseau
    net_io = psutil.net_io_counters()
    
    # Informations des processus
    process = psutil.Process()
    process_memory = process.memory_info()
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "cpu": {
            "count": cpu_count,
            "percent": psutil.cpu_percent(interval=1),
            "frequency": {
                "current": cpu_freq.current if cpu_freq else None,
                "min": cpu_freq.min if cpu_freq else None,
                "max": cpu_freq.max if cpu_freq else None
            }
        },
        "memory": {
            "total": memory.total,
            "available": memory.available,
            "percent": memory.percent,
            "used": memory.used,
            "free": memory.free
        },
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent
        },
        "network": {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv
        },
        "process": {
            "memory_rss": process_memory.rss,
            "memory_vms": process_memory.vms,
            "cpu_percent": process.cpu_percent()
        },
        "configuration": {
            "rpi_mode": settings.is_rpi_mode,
            "low_memory_mode": settings.low_memory_mode,
            "max_workers": settings.max_workers,
            "scraping_concurrent_requests": settings.scraping_concurrent_requests
        }
    }


@router.get("/monitoring/alerts")
async def get_alerts():
    """Récupère les alertes système."""
    
    alerts = []
    
    # Vérifications pour RPi
    if settings.is_rpi_mode:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        if cpu_percent > 90:
            alerts.append({
                "level": "critical",
                "message": f"CPU usage is very high: {cpu_percent}%",
                "timestamp": datetime.utcnow().isoformat()
            })
        elif cpu_percent > 80:
            alerts.append({
                "level": "warning",
                "message": f"CPU usage is high: {cpu_percent}%",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        if memory.percent > 95:
            alerts.append({
                "level": "critical",
                "message": f"Memory usage is very high: {memory.percent}%",
                "timestamp": datetime.utcnow().isoformat()
            })
        elif memory.percent > 90:
            alerts.append({
                "level": "warning",
                "message": f"Memory usage is high: {memory.percent}%",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        if disk.percent > 98:
            alerts.append({
                "level": "critical",
                "message": f"Disk usage is very high: {disk.percent}%",
                "timestamp": datetime.utcnow().isoformat()
            })
        elif disk.percent > 95:
            alerts.append({
                "level": "warning",
                "message": f"Disk usage is high: {disk.percent}%",
                "timestamp": datetime.utcnow().isoformat()
            })
    
    return {
        "alerts": alerts,
        "total": len(alerts),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/monitoring/logs")
async def get_recent_logs(lines: int = 100):
    """Récupère les logs récents."""
    
    try:
        # Lit les derniers logs
        with open("logs/jobhunter.log", "r") as f:
            all_lines = f.readlines()
            recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
        
        return {
            "logs": [line.strip() for line in recent_lines],
            "total_lines": len(recent_lines),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except FileNotFoundError:
        return {
            "logs": [],
            "total_lines": 0,
            "message": "Log file not found",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "logs": [],
            "total_lines": 0,
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }