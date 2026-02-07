"""Routes pour le scraping."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel
from celery.result import AsyncResult

from app.scrapers.manager import scraping_manager
from app.tasks.scraping import scrape_all_sites_task, scrape_specific_sites_task, get_task_status

router = APIRouter()


class ScrapingRequest(BaseModel):
    """Modèle pour les requêtes de scraping."""
    search_terms: List[str]
    sites: Optional[List[str]] = None
    location: Optional[str] = "France"
    max_pages: Optional[int] = 10
    days: Optional[int] = 7
    contract_type: Optional[str] = None
    experience: Optional[str] = None
    salary: Optional[str] = None
    remote: Optional[bool] = None


class ScrapingResponse(BaseModel):
    """Modèle pour les réponses de scraping."""
    task_id: str
    status: str
    message: str


@router.post("/scraping/start", response_model=ScrapingResponse)
async def start_scraping(request: ScrapingRequest, background_tasks: BackgroundTasks):
    """Démarre une tâche de scraping."""
    
    # Valide les sites
    if request.sites:
        available_sites = scraping_manager.get_available_scrapers()
        invalid_sites = [site for site in request.sites if site not in available_sites]
        if invalid_sites:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid sites: {invalid_sites}. Available: {available_sites}"
            )
    
    # Prépare les filtres
    filters = {
        "location": request.location,
        "max_pages": request.max_pages,
        "days": request.days,
        "contract_type": request.contract_type,
        "experience": request.experience,
        "salary": request.salary,
        "remote": request.remote,
    }
    
    # Supprime les valeurs None
    filters = {k: v for k, v in filters.items() if v is not None}
    
    try:
        if request.sites:
            # Scraping de sites spécifiques
            task = scrape_specific_sites_task.delay(
                request.sites,
                request.search_terms,
                **filters
            )
        else:
            # Scraping de tous les sites
            task = scrape_all_sites_task.delay(
                request.search_terms,
                **filters
            )
        
        return ScrapingResponse(
            task_id=task.id,
            status="started",
            message="Scraping task started successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start scraping: {str(e)}")


@router.get("/scraping/status/{task_id}")
async def get_scraping_status(task_id: str):
    """Récupère le statut d'une tâche de scraping."""
    try:
        status = get_task_status(task_id)
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get task status: {str(e)}")


@router.get("/scraping/sites")
async def get_available_sites():
    """Récupère la liste des sites disponibles."""
    sites = scraping_manager.get_available_scrapers()
    
    sites_info = {}
    for site in sites:
        info = scraping_manager.get_scraper_info(site)
        if info:
            sites_info[site] = info
    
    return {
        "sites": sites_info,
        "total": len(sites)
    }


@router.get("/scraping/sites/{site_name}")
async def get_site_info(site_name: str):
    """Récupère les informations sur un site spécifique."""
    info = scraping_manager.get_scraper_info(site_name)
    
    if not info:
        raise HTTPException(status_code=404, detail="Site not found")
    
    return info


@router.post("/scraping/test/{site_name}")
async def test_site_scraping(site_name: str, request: ScrapingRequest):
    """Teste le scraping d'un site spécifique."""
    
    # Vérifie que le site existe
    if site_name not in scraping_manager.get_available_scrapers():
        raise HTTPException(status_code=404, detail="Site not found")
    
    try:
        # Lance un test avec une seule page
        filters = {
            "location": request.location,
            "max_pages": 1,  # Limite à 1 page pour le test
            "days": request.days,
            "contract_type": request.contract_type,
            "experience": request.experience,
            "salary": request.salary,
            "remote": request.remote,
        }
        
        filters = {k: v for k, v in filters.items() if v is not None}
        
        task = scrape_specific_sites_task.delay(
            [site_name],
            request.search_terms,
            **filters
        )
        
        return ScrapingResponse(
            task_id=task.id,
            status="started",
            message=f"Test scraping started for {site_name}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start test scraping: {str(e)}")


@router.delete("/scraping/tasks/{task_id}")
async def cancel_scraping_task(task_id: str):
    """Annule une tâche de scraping."""
    try:
        result = AsyncResult(task_id)
        result.revoke(terminate=True)
        
        return {
            "message": "Task cancelled successfully",
            "task_id": task_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to cancel task: {str(e)}")


@router.get("/scraping/history")
async def get_scraping_history():
    """Récupère l'historique des tâches de scraping."""
    # TODO: Implémenter la récupération de l'historique depuis la DB
    return {
        "message": "Scraping history not implemented yet",
        "tasks": []
    }