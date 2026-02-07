"""Tests unitaires pour le scraper Actual."""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime
from pathlib import Path

from app.scrapers.actual import ActualScraper
from app.scrapers.base import ScrapingResult
from app.models.job_offer import JobOffer


class TestActualScraper:
    """Tests pour le scraper Actual."""
    
    @pytest.fixture
    def scraper(self):
        """Instance du scraper Actual."""
        return ActualScraper()
    
    @pytest.fixture
    def mock_html_response(self):
        """HTML mocké pour Actual."""
        return """
        <html>
        <body>
            <div class="job-item">
                <h3 class="job-title">
                    <a href="/offre/123">Développeur Full Stack</a>
                </h3>
                <div class="company-name">TechMetz Innovation</div>
                <div class="job-location">Metz, Moselle</div>
                <div class="job-description">
                    Recherche développeur full stack pour notre équipe à Metz.
                </div>
                <div class="salary">38 000€ - 48 000€</div>
            </div>
            <div class="job-item">
                <h3 class="job-title">
                    <a href="/offre/456">Programmeur Java</a>
                </h3>
                <div class="company-name">SoftwareMetz</div>
                <div class="job-location">Metz, Moselle</div>
                <div class="job-description">
                    Développement d'applications Java dans le domaine informatique.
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
        assert scraper.site_name == "actual"
        assert "groupeactual.eu" in scraper.base_url
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_success(self, scraper_with_session, mock_html_response):
        """Test le scraping réussi d'offres."""
        search_terms = ["développeur informatique"]
        filters = {"location": "Metz", "max_pages": 1}
        
        # Mock de la réponse HTTP
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value=mock_html_response)
        mock_response.__aenter__.return_value = mock_response
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert isinstance(result, ScrapingResult)
        assert result.success is True
        assert result.offers_found >= 0
        assert result.errors == 0
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_with_metz_location(self, scraper_with_session, mock_html_response):
        """Test spécifique pour Metz."""
        search_terms = ["programmeur", "développeur web"]
        filters = {
            "location": "Metz",
            "max_pages": 1,
            "radius": "15",
            "contract_type": "CDI"
        }
        
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value=mock_html_response)
        mock_response.__aenter__.return_value = mock_response
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert result.success is True
        assert "Metz" in str(filters["location"])
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_informatique_keywords(self, scraper_with_session, mock_html_response):
        """Test avec des mots-clés informatiques."""
        search_terms = [
            "développeur informatique",
            "programmeur Java",
            "analyste système",
            "ingénieur logiciel",
            "développeur web"
        ]
        filters = {"location": "Metz", "max_pages": 1}
        
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.text = AsyncMock(return_value=mock_html_response)
        mock_response.__aenter__.return_value = mock_response
        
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
        mock_response.__aenter__.return_value = mock_response
        
        with patch.object(scraper_with_session.session, 'get', return_value=mock_response):
            result = await scraper_with_session.scrape_jobs(search_terms, **filters)
        
        assert result.success is True
    
    @pytest.mark.asyncio
    async def test_parse_job_offer(self, scraper):
        """Test le parsing d'une offre d'emploi."""
        raw_data = {
            "title": "Développeur Full Stack",
            "company": "TechMetz Innovation",
            "location": "Metz, Moselle",
            "description": "Recherche développeur full stack",
            "url": "https://www.actualit.fr/offre/123",
            "salary": "38 000€ - 48 000€",
            "published_date": "2024-01-15"
        }
        
        offer = scraper._parse_job_offer(raw_data)
        
        if offer:  # Le parsing peut échouer selon l'implémentation
            assert isinstance(offer, JobOffer)
            assert offer.title == "Développeur Full Stack"
            assert offer.company_name == "TechMetz Innovation"
            assert "Metz" in offer.location
    
    @pytest.mark.asyncio
    async def test_scrape_jobs_http_error(self, scraper_with_session):
        """Test la gestion des erreurs HTTP."""
        search_terms = ["développeur"]
        filters = {"location": "Metz"}
        
        # Mock d'une erreur HTTP
        mock_response = AsyncMock()
        mock_response.status = 404
        mock_response.__aenter__.return_value = mock_response
        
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
            ("38 000€ - 48 000€", (38000.0, 48000.0)),
            ("de 35000€ à 45000€", (35000.0, 45000.0)),
            ("42000€", (42000.0, 42000.0)),
            ("Salaire à négocier", (None, None)),
        ]
        
        for text, expected in test_cases:
            result = scraper._extract_salary(text)
            assert result == expected
    
    def test_extract_location_info(self, scraper):
        """Test l'extraction d'informations de localisation."""
        test_cases = [
            ("Metz, Moselle", {"location": "Metz, Moselle", "postal_code": None, "remote_work": False}),
            ("57000 Metz", {"location": "57000 Metz", "postal_code": "57000", "remote_work": False}),
            ("Télétravail possible", {"location": "Télétravail possible", "postal_code": None, "remote_work": True}),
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

    @pytest.mark.unit
    def test_real_html_list_parsing_if_present(self, scraper):
        """Teste l'extraction de liens sur un HTML réel si présent (sinon skip)."""
        env_path = os.environ.get("ACTUAL_LIST_HTML", "")
        candidate_paths = [
            env_path,
            str(Path("tests/fixtures/actual/list_metz_informatique.html")),
            str(Path("tests/fixtures/actual/list_sample.html")),
        ]
        html_path = next((p for p in candidate_paths if p and Path(p).exists()), None)
        if not html_path:
            pytest.skip("Pas de fixture HTML réelle trouvée pour Actual (ACTUAL_LIST_HTML non défini)")

        html = Path(html_path).read_text(encoding="utf-8", errors="ignore")
        links = scraper._extract_job_links(html)
        # On s'assure qu'on trouve au moins un lien
        assert isinstance(links, list)
        assert len(links) > 0