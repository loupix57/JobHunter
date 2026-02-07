"""Routes de santé de l'API."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import psutil

from app.core.database import get_db
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Vérification de santé basique."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


@router.get("/health/detailed")
async def detailed_health_check(db: Session = Depends(get_db)):
    """Vérification de santé détaillée."""
    try:
        # Test de la base de données
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    # Informations système
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Vérification des ressources pour RPi
    rpi_warnings = []
    if settings.is_rpi_mode:
        if cpu_percent > 80:
            rpi_warnings.append("CPU usage high")
        if memory.percent > 90:
            rpi_warnings.append("Memory usage high")
        if disk.percent > 95:
            rpi_warnings.append("Disk usage high")
    
    return {
        "status": "healthy" if db_status == "healthy" and not rpi_warnings else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "system": {
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "disk_percent": disk.percent,
            "rpi_mode": settings.is_rpi_mode,
            "warnings": rpi_warnings
        },
        "version": "1.0.0"
    }