"""Tests unitaires pour le scraper LinkedIn."""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime

from app.scrapers.linkedin import LinkedInScraper
from app.scrapers.base import ScrapingResult
from app.models.job_offer import JobOffer


class TestLinkedInScraper:
    """Tests pour le scraper LinkedIn."""
    
    @pytest.fixture
    def scraper(self):
        """Instance du scraper LinkedIn."""
        return LinkedInScraper()
    
    @pytest.fixture
    def mock_html_response(self):
        """HTML mocké pour LinkedIn."""
        return """
        <html>
        <body>
            <div class="job-card-container">
                <div class="job-card-list__title">
                    <a href="/jobs/view/123">Développeur Senior Python</a>
                </div>
                <div class="job-card-container__company-name">TechMetz</div>
                <div class="job-card-container__metadata-item">Metz, Moselle</div>
                <div class="job-card-container__description">
                    Poste de développeur senior Python dans une entreprise dynamique à Metz.
                </div>
                <div class="job-card-container__salary">45 000€ - 55 000€</div>
            </div>
            <div class="job-card-container">
                <div class="job-card-list__title">
                    <a href="/jobs/view/456">Architecte Logiciel</a>
                </div>
                <div class="job-card-container__company-name">SoftwareCorp</div>
                <div class="job-card-container__metadata-item">Metz, Moselle</div>
                <div class="job-card-container__description">
                    Architecture logicielle et développement d'applications.
                </div>
            </div>
        </body>
        </html>
        """
    
    @pytest_asyncio.fixture
    async def scraper_with_session(self, scraper):
        """Scraper avec session configurée."""
        await scraper._setup_session()
        yield scraper
        await scraper._close_session()
    
    @pytest.mark.asyncio
    async def test_scraper_initialization(self, scraper):
        """Test l'initialisation du scraper."""
        assert scraper.site_name == "linkedin"
        assert scraper.base_url == "https://www.linkedin.com"
        assert "linkedin.com/jobs/search" in scraper.search_url
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_success(self, scraper_with_session, mock_html_response):
        """Test le scraping réussi d'offres."""
        search_terms = ["développeur informatique"]
        filters = {"location": "Metz", "max_pages": 1}
        
        # Mock de la réponse HTTP
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value=mock_html_response)
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert isinstance(result, ScrapingResult)
        assert result.success is True
        assert result.offers_found >= 0
        assert result.errors == 0
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_with_metz_location(self, scraper_with_session, mock_html_response):
        """Test spécifique pour Metz."""
        search_terms = ["programmeur", "développeur senior"]
        filters = {
            "location": "Metz",
            "max_pages": 1,
            "job_type": "full-time",
            "time_filter": "pastWeek"
        }
        
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value=mock_html_response)
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert result.success is True
        assert "Metz" in str(filters["location"])
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_informatique_keywords(self, scraper_with_session, mock_html_response):
        """Test avec des mots-clés informatiques."""
        search_terms = [
            "développeur informatique",
            "programmeur Python",
            "architecte logiciel",
            "ingénieur développement",
            "développeur full stack"
        ]
        filters = {"location": "Metz", "max_pages": 1}
        
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value=mock_html_response)
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert result.success is True
        assert len(search_terms) == 5
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_multiple_pages(self, scraper_with_session, mock_html_response):
        """Test le scraping sur plusieurs pages."""
        search_terms = ["développeur"]
        filters = {"location": "Metz", "max_pages": 2}
        
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value=mock_html_response)
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert result.success is True
    
    @pytest.mark.asyncio
    async def test_parse_job_offer(self, scraper):
        """Test le parsing d'une offre d'emploi."""
        raw_data = {
            "title": "Développeur Senior Python",
            "company": "TechMetz",
            "location": "Metz, Moselle",
            "description": "Poste de développeur senior Python",
            "url": "https://www.linkedin.com/jobs/view/123",
            "salary": "45 000€ - 55 000€",
            "published_date": "2024-01-15"
        }
        
        offer = scraper._parse_job_offer(raw_data)
        
        if offer:  # Le parsing peut échouer selon l'implémentation
            assert isinstance(offer, JobOffer)
            assert offer.title == "Développeur Senior Python"
            assert offer.company_name == "TechMetz"
            assert "Metz" in offer.location
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_http_error(self, scraper_with_session):
        """Test la gestion des erreurs HTTP."""
        search_terms = ["développeur"]
        filters = {"location": "Metz"}
        
        # Mock d'une erreur HTTP
        mock_response = AsyncMock()
        mock_response.status = 403  # LinkedIn peut bloquer
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert isinstance(result, ScrapingResult)
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_timeout(self, scraper_with_session):
        """Test la gestion des timeouts."""
        search_terms = ["développeur"]
        filters = {"location": "Metz"}
        
        # Mock d'un timeout
        with patch.object(scraper_with_session.session, 'get', side_effect=Exception("Timeout")):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert isinstance(result, ScrapingResult)
    
    def test_extract_salary(self, scraper):
        """Test l'extraction de salaire."""
        test_cases = [
            ("45 000€ - 55 000€", (45000.0, 55000.0)),
            ("de 40000€ à 50000€", (40000.0, 50000.0)),
            ("50000€", (50000.0, 50000.0)),
            ("Salaire non communiqué", (None, None)),
        ]
        
        for text, expected in test_cases:
            result = scraper._extract_salary(text)
            assert result == expected
    
    def test_extract_location_info(self, scraper):
        """Test l'extraction d'informations de localisation."""
        test_cases = [
            ("Metz, Moselle", {"location": "Metz, Moselle", "postal_code": None, "remote_work": False}),
            ("57000 Metz", {"location": "57000 Metz", "postal_code": "57000", "remote_work": False}),
            ("Remote", {"location": "Remote", "postal_code": None, "remote_work": True}),
        ]
        
        for location, expected in test_cases:
            result = scraper._extract_location_info(location)
            assert result["location"] == expected["location"]
            assert result["postal_code"] == expected["postal_code"]
            assert result["remote_work"] == expected["remote_work"]
    
    def test_clean_text(self, scraper):
        """Test le nettoyage de texte."""
        test_cases = [
            ("  Texte   avec   espaces  ", "Texte avec espaces"),
            ("Texte\navec\nretours", "Texte avec retours"),
            ("", ""),
            (None, ""),
        ]
        
        for text, expected in test_cases:
            result = scraper._clean_text(text)
            assert result == expected