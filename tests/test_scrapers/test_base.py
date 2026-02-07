"""Tests de base pour tous les scrapers."""

import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime

from app.scrapers.base import BaseScraper, ScrapingResult
from app.models.job_offer import JobOffer


class TestBaseScraper:
    """Tests pour la classe de base des scrapers."""
    
    @pytest.fixture
    def mock_scraper(self):
        """Mock d'un scraper héritant de BaseScraper."""
        class MockScraper(BaseScraper):
            def __init__(self):
                super().__init__("mock_site")
                self.base_url = "https://mock-site.com"
                self.search_url = "https://mock-site.com/search"
            
            async def scrape_jobs(self, search_terms, **filters):
                return ScrapingResult(
                    success=True,
                    offers_found=2,
                    new_offers=2,
                    duplicates=0,
                    errors=0,
                    duration=1.5
                )
            
            def _parse_job_offer(self, raw_data):
                return JobOffer(
                    title=raw_data.get("title", "Test Job"),
                    company_name=raw_data.get("company", "Test Company"),
                    location=raw_data.get("location", "Test Location"),
                    url=raw_data.get("url", "https://test.com"),
                    source_site=self.site_name,
                    external_id=raw_data.get("id", "test_123")
                )
        
        return MockScraper()
    
    def test_scraper_initialization(self, mock_scraper):
        """Test l'initialisation d'un scraper."""
        assert mock_scraper.site_name == "mock_site"
        assert mock_scraper.base_url == "https://mock-site.com"
        assert mock_scraper.search_url == "https://mock-site.com/search"
        assert mock_scraper.session_id is None
        assert mock_scraper.session is None
    
    def test_get_headers(self, mock_scraper):
        """Test la génération des headers HTTP."""
        headers = mock_scraper._get_headers()
        
        assert "Accept" in headers
        assert "Accept-Language" in headers
        assert "User-Agent" in headers
        assert "fr-FR" in headers["Accept-Language"]
    
    def test_clean_text(self, mock_scraper):
        """Test le nettoyage de texte."""
        test_cases = [
            ("  Texte   avec   espaces  ", "Texte avec espaces"),
            ("Texte\navec\nretours", "Texte avec retours"),
            ("Texte\tavec\ttabs", "Texte avec tabs"),
            ("", ""),
            (None, ""),
            ("Texte normal", "Texte normal"),
        ]
        
        for text, expected in test_cases:
            result = mock_scraper._clean_text(text)
            assert result == expected
    
    def test_extract_salary(self, mock_scraper):
        """Test l'extraction de salaire."""
        test_cases = [
            ("35 000€ - 45 000€ par an", (35000.0, 45000.0)),
            ("de 30000€ à 40000€", (30000.0, 40000.0)),
            ("40000€", (40000.0, 40000.0)),
            ("35 000€ à 45 000€", (35000.0, 45000.0)),
            ("Salaire non spécifié", (None, None)),
            ("", (None, None)),
            (None, (None, None)),
        ]
        
        for text, expected in test_cases:
            result = mock_scraper._extract_salary(text)
            assert result == expected
    
    def test_extract_location_info(self, mock_scraper):
        """Test l'extraction d'informations de localisation."""
        test_cases = [
            ("Metz, Moselle", {
                "location": "Metz, Moselle",
                "postal_code": None,
                "remote_work": False
            }),
            ("57000 Metz", {
                "location": "57000 Metz",
                "postal_code": "57000",
                "remote_work": False
            }),
            ("Télétravail", {
                "location": "Télétravail",
                "postal_code": None,
                "remote_work": True
            }),
            ("Remote work", {
                "location": "Remote work",
                "postal_code": None,
                "remote_work": True
            }),
            ("À distance", {
                "location": "À distance",
                "postal_code": None,
                "remote_work": True
            }),
            ("", {}),
            (None, {}),
        ]
        
        for location, expected in test_cases:
            result = mock_scraper._extract_location_info(location)
            if expected == {}:
                assert result == {}
            else:
                assert result["location"] == expected["location"]
                assert result["postal_code"] == expected["postal_code"]
                assert result["remote_work"] == expected["remote_work"]
    
    def test_is_duplicate(self, mock_scraper):
        """Test la détection de doublons."""
        # Pour l'instant, la méthode retourne toujours False
        offer = JobOffer(
            title="Test Job",
            company_name="Test Company",
            location="Metz",
            url="https://test.com",
            source_site="test",
            external_id="123"
        )
        
        result = mock_scraper._is_duplicate(offer)
        assert result is False  # Pour l'instant
    
    @pytest.mark.asyncio
    async def test_start_session(self, mock_scraper):
        """Test le démarrage d'une session."""
        search_terms = ["développeur"]
        filters = {"location": "Metz"}
        
        session_id = await mock_scraper.start_session(search_terms, **filters)
        
        assert session_id is not None
        assert mock_scraper.session_id == session_id
    
    @pytest.mark.asyncio
    async def test_end_session(self, mock_scraper):
        """Test la fin d'une session."""
        result = ScrapingResult(
            success=True,
            offers_found=5,
            new_offers=3,
            duplicates=2,
            errors=0,
            duration=2.5
        )
        
        # Démarre une session d'abord
        await mock_scraper.start_session(["test"])
        
        # Termine la session
        await mock_scraper.end_session(result)
        
        # Vérifie que la session est terminée (pas d'assertion spécifique pour l'instant)
        assert mock_scraper.session_id is not None
    
    def test_scraping_result_creation(self):
        """Test la création d'un résultat de scraping."""
        result = ScrapingResult(
            success=True,
            offers_found=10,
            new_offers=8,
            duplicates=2,
            errors=0,
            duration=3.2,
            error_message=None
        )
        
        assert result.success is True
        assert result.offers_found == 10
        assert result.new_offers == 8
        assert result.duplicates == 2
        assert result.errors == 0
        assert result.duration == 3.2
        assert result.error_message is None
    
    def test_scraping_result_with_error(self):
        """Test la création d'un résultat avec erreur."""
        result = ScrapingResult(
            success=False,
            offers_found=0,
            new_offers=0,
            duplicates=0,
            errors=1,
            duration=0.5,
            error_message="Network timeout"
        )
        
        assert result.success is False
        assert result.offers_found == 0
        assert result.new_offers == 0
        assert result.duplicates == 0
        assert result.errors == 1
        assert result.duration == 0.5
        assert result.error_message == "Network timeout"