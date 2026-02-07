"""Tests d'intégration pour tous les scrapers."""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch
from datetime import datetime

from app.scrapers.manager import ScrapingManager
from app.scrapers.base import ScrapingResult


class TestScrapingManager:
    """Tests d'intégration pour le gestionnaire de scrapers."""
    
    @pytest.fixture
    def manager(self):
        """Instance du gestionnaire de scrapers."""
        return ScrapingManager()
    
    @pytest.fixture
    def mock_responses(self):
        """Réponses mockées pour tous les scrapers."""
        return {
            "indeed": """
                <html><body>
                    <div class="jobsearch-SerpJobCard">
                        <h2><a href="/viewjob?jk=123">Développeur Python Metz</a></h2>
                        <div class="companyName">TechCorp</div>
                        <div class="companyLocation">Metz, Moselle</div>
                    </div>
                </body></html>
            """,
            "hellowork": """
                <html><body>
                    <div class="job-card">
                        <h3><a href="/emploi/detail/123">Développeur Full Stack</a></h3>
                        <div class="company-name">InnovTech Metz</div>
                        <div class="job-location">Metz, Moselle</div>
                    </div>
                </body></html>
            """,
            "linkedin": """
                <html><body>
                    <div class="job-card-container">
                        <div class="job-card-list__title">
                            <a href="/jobs/view/123">Développeur Senior</a>
                        </div>
                        <div class="job-card-container__company-name">TechMetz</div>
                        <div class="job-card-container__metadata-item">Metz, Moselle</div>
                    </div>
                </body></html>
            """,
            "france_travail": {
                "resultats": [
                    {
                        "id": "123",
                        "intitule": "Développeur Informatique",
                        "entreprise": {"nom": "TechMetz Solutions"},
                        "lieuTravail": {"libelle": "Metz, Moselle"},
                        "typeContrat": "CDI"
                    }
                ]
            },
            "actual": """
                <html><body>
                    <div class="job-item">
                        <h3><a href="/offre/123">Programmeur Java</a></h3>
                        <div class="company-name">SoftwareMetz</div>
                        <div class="job-location">Metz, Moselle</div>
                    </div>
                </body></html>
            """
        }
    
    def test_manager_initialization(self, manager):
        """Test l'initialisation du gestionnaire."""
        available_scrapers = manager.get_available_scrapers()
        assert len(available_scrapers) == 5
        assert "indeed" in available_scrapers
        assert "hellowork" in available_scrapers
        assert "linkedin" in available_scrapers
        assert "france_travail" in available_scrapers
        assert "actual" in available_scrapers
    
    def test_get_scraper_info(self, manager):
        """Test la récupération d'informations sur les scrapers."""
        info = manager.get_scraper_info("indeed")
        assert info is not None
        assert info["name"] == "indeed"
        assert "base_url" in info
        assert "search_url" in info
        assert "supported_filters" in info
    
    def test_get_scraper_info_unknown(self, manager):
        """Test avec un scraper inconnu."""
        info = manager.get_scraper_info("unknown_scraper")
        assert info is None
    
    @pytest.mark.asyncio
    async def test_scrape_specific_sites(self, manager, mock_responses):
        """Test le scraping de sites spécifiques."""
        site_names = ["indeed", "hellowork"]
        search_terms = ["développeur informatique"]
        filters = {"location": "Metz", "max_pages": 1}
        
        # Mock des réponses pour les sites spécifiques
        async def mock_get(url, **kwargs):
            mock_response = AsyncMock()
            mock_response.status = 200
            
            if "indeed" in url:
                mock_response.text = AsyncMock(return_value=mock_responses["indeed"])
            elif "hellowork" in url:
                mock_response.text = AsyncMock(return_value=mock_responses["hellowork"])
            else:
                mock_response.text = AsyncMock(return_value="<html></html>")
            
            return mock_response
        
        with patch('aiohttp.ClientSession.get', side_effect=mock_get):
            results = await manager.scrape_specific_sites(site_names, search_terms, **filters)
        
        assert len(results) == 2
        assert "indeed" in results
        assert "hellowork" in results
        
        for site_name, result in results.items():
            assert isinstance(result, ScrapingResult)
    
    @pytest.mark.asyncio
    async def test_scrape_all_sites(self, manager, mock_responses):
        """Test le scraping de tous les sites."""
        search_terms = ["développeur informatique"]
        filters = {"location": "Metz", "max_pages": 1}
        
        # Mock des réponses pour tous les sites
        async def mock_get(url, **kwargs):
            mock_response = AsyncMock()
            mock_response.status = 200
            
            if "indeed" in url:
                mock_response.text = AsyncMock(return_value=mock_responses["indeed"])
            elif "hellowork" in url:
                mock_response.text = AsyncMock(return_value=mock_responses["hellowork"])
            elif "linkedin" in url:
                mock_response.text = AsyncMock(return_value=mock_responses["linkedin"])
            elif "actual" in url:
                mock_response.text = AsyncMock(return_value=mock_responses["actual"])
            elif "pole-emploi" in url:
                mock_response.json = AsyncMock(return_value=mock_responses["france_travail"])
            else:
                mock_response.text = AsyncMock(return_value="<html></html>")
            
            return mock_response
        
        with patch('aiohttp.ClientSession.get', side_effect=mock_get):
            results = await manager.scrape_all_sites(search_terms, **filters)
        
        assert len(results) == 5
        for site_name in ["indeed", "hellowork", "linkedin", "france_travail", "actual"]:
            assert site_name in results
            assert isinstance(results[site_name], ScrapingResult)
    
    @pytest.mark.asyncio
    async def test_scrape_with_metz_location(self, manager, mock_responses):
        """Test spécifique pour Metz."""
        search_terms = ["programmeur", "développeur web", "analyste système"]
        filters = {
            "location": "Metz",
            "max_pages": 1,
            "contract_type": "CDI",
            "experience": "junior"
        }
        
        async def mock_get(url, **kwargs):
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.text = AsyncMock(return_value=mock_responses["indeed"])
            return mock_response
        
        with patch('aiohttp.ClientSession.get', side_effect=mock_get):
            results = await manager.scrape_specific_sites(["indeed"], search_terms, **filters)
        
        assert "indeed" in results
        assert results["indeed"].success is True
    
    @pytest.mark.asyncio
    async def test_scrape_with_informatique_keywords(self, manager, mock_responses):
        """Test avec des mots-clés informatiques."""
        search_terms = [
            "développeur informatique",
            "programmeur Python",
            "analyste système",
            "ingénieur logiciel",
            "développeur web",
            "architecte logiciel"
        ]
        filters = {"location": "Metz", "max_pages": 1}
        
        async def mock_get(url, **kwargs):
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.text = AsyncMock(return_value=mock_responses["indeed"])
            return mock_response
        
        with patch('aiohttp.ClientSession.get', side_effect=mock_get):
            results = await manager.scrape_specific_sites(["indeed"], search_terms, **filters)
        
        assert "indeed" in results
        assert results["indeed"].success is True
    
    @pytest.mark.asyncio
    async def test_scrape_error_handling(self, manager):
        """Test la gestion des erreurs."""
        search_terms = ["développeur"]
        filters = {"location": "Metz"}
        
        # Mock d'une erreur
        async def mock_get(url, **kwargs):
            raise Exception("Network error")
        
        with patch('aiohttp.ClientSession.get', side_effect=mock_get):
            results = await manager.scrape_specific_sites(["indeed"], search_terms, **filters)
        
        assert "indeed" in results
        assert isinstance(results["indeed"], ScrapingResult)
        # Le résultat peut être success=False ou gérer l'erreur différemment
    
    @pytest.mark.asyncio
    async def test_scrape_unknown_site(self, manager):
        """Test avec un site inconnu."""
        search_terms = ["développeur"]
        filters = {"location": "Metz"}
        
        results = await manager.scrape_specific_sites(["unknown_site"], search_terms, **filters)
        
        # Le site inconnu ne devrait pas être dans les résultats
        assert "unknown_site" not in results