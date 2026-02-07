"""Scraper pour LinkedIn Jobs."""

import re
from typing import List, Dict, Any, Optional
from urllib.parse import urlencode, urljoin
from datetime import datetime

from app.scrapers.base import BaseScraper, ScrapingResult
from app.models.job_offer import JobOffer


class LinkedInScraper(BaseScraper):
    """Scraper pour LinkedIn Jobs."""
    
    def __init__(self):
        super().__init__("linkedin")
        self.base_url = "https://www.linkedin.com"
        self.search_url = "https://www.linkedin.com/jobs/search"
        
    async def scrape_jobs(self, search_terms: List[str], **filters) -> ScrapingResult:
        """Scrape les offres LinkedIn."""
        start_time = datetime.now()
        offers_found = 0
        new_offers = 0
        duplicates = 0
        errors = 0
        
        try:
            session_id = await self.start_session(search_terms, **filters)
            
            for search_term in search_terms:
                logger.info(f"Scraping LinkedIn for: {search_term}")
                
                # Paramètres de recherche
                params = {
                    'keywords': search_term,
                    'location': filters.get('location', 'France'),
                    'f_TPR': filters.get('time_filter', 'r86400'),  # 24h par défaut
                    'f_JT': filters.get('job_type', ''),
                    'f_E': filters.get('experience', ''),
                    'f_SB2': filters.get('salary', ''),
                    'start': 0,
                }
                
                page = 0
                max_pages = filters.get('max_pages', 10)
                
                while page < max_pages:
                    params['start'] = page * 25  # LinkedIn affiche 25 résultats par page
                    url = f"{self.search_url}?{urlencode(params)}"
                    
                    logger.info(f"Fetching page {page + 1}: {url}")
                    
                    response = await self._make_request(url)
                    if not response:
                        errors += 1
                        break
                        
                    html = await response.text()
                    job_links = self._extract_job_links(html)
                    
                    if not job_links:
                        logger.info("No more job links found, stopping")
                        break
                        
                    # Scraper chaque offre
                    for job_link in job_links:
                        try:
                            offer = await self._scrape_job_detail(job_link)
                            if offer:
                                offers_found += 1
                                
                                if self._is_duplicate(offer):
                                    duplicates += 1
                                else:
                                    # TODO: Sauvegarder en DB
                                    new_offers += 1
                                    
                        except Exception as e:
                            logger.error(f"Error scraping job {job_link}: {e}")
                            errors += 1
                            
                        await self._delay()
                        
                    page += 1
                    await self._delay()
                    
            duration = (datetime.now() - start_time).total_seconds()
            result = ScrapingResult(
                success=True,
                offers_found=offers_found,
                new_offers=new_offers,
                duplicates=duplicates,
                errors=errors,
                duration=duration
            )
            
            await self.end_session(result)
            return result
            
        except Exception as e:
            logger.error(f"Error in LinkedIn scraping: {e}")
            duration = (datetime.now() - start_time).total_seconds()
            return ScrapingResult(
                success=False,
                offers_found=offers_found,
                new_offers=new_offers,
                duplicates=duplicates,
                errors=errors + 1,
                duration=duration,
                error_message=str(e)
            )
            
    def _extract_job_links(self, html: str) -> List[str]:
        """Extrait les liens vers les offres d'emploi."""
        from bs4 import BeautifulSoup
        
        soup = BeautifulSoup(html, 'html.parser')
        links = []
        
        # Recherche des liens d'offres LinkedIn
        job_cards = soup.find_all('div', class_='job-search-card')
        
        for card in job_cards:
            link_elem = card.find('a', href=True)
            if link_elem:
                href = link_elem['href']
                if href.startswith('/'):
                    href = urljoin(self.base_url, href)
                links.append(href)
                
        return links
        
    async def _scrape_job_detail(self, url: str) -> Optional[JobOffer]:
        """Scrape les détails d'une offre d'emploi."""
        response = await self._make_request(url)
        if not response:
            return None
            
        html = await response.text()
        return self._parse_job_offer({'url': url, 'html': html})
        
    def _parse_job_offer(self, raw_data: Dict[str, Any]) -> Optional[JobOffer]:
        """Parse une offre d'emploi LinkedIn."""
        from bs4 import BeautifulSoup
        
        html = raw_data.get('html', '')
        url = raw_data.get('url', '')
        
        if not html or not url:
            return None
            
        soup = BeautifulSoup(html, 'html.parser')
        
        try:
            # Titre
            title_elem = soup.find('h1', class_='top-card-layout__title')
            title = self._clean_text(title_elem.get_text()) if title_elem else ""
            
            if not title:
                return None
                
            # Entreprise
            company_elem = soup.find('a', class_='topcard__org-name-link')
            company_name = ""
            if company_elem:
                company_name = self._clean_text(company_elem.get_text())
            else:
                # Fallback sur d'autres sélecteurs
                company_elem = soup.find('span', class_='topcard__flavor')
                if company_elem:
                    company_name = self._clean_text(company_elem.get_text())
                        
            # Localisation
            location_elem = soup.find('span', class_='topcard__flavor--bullet')
            location = ""
            if location_elem:
                location = self._clean_text(location_elem.get_text())
                
            # Description
            description_elem = soup.find('div', class_='show-more-less-html__markup')
            description = self._clean_text(description_elem.get_text()) if description_elem else ""
            
            # Salaire
            salary_elem = soup.find('span', class_='job-criteria__text')
            salary_min, salary_max = None, None
            if salary_elem:
                salary_text = salary_elem.get_text()
                salary_min, salary_max = self._extract_salary(salary_text)
                
            # Date de publication
            published_date = None
            date_elem = soup.find('time', class_='job-criteria__text')
            if date_elem:
                date_text = date_elem.get_text()
                published_date = self._parse_date(date_text)
                
            # Type de contrat
            job_type = self._extract_job_type(description)
            
            # Compétences
            skills = self._extract_skills(description)
            
            # External ID depuis l'URL
            external_id = self._extract_external_id(url)
            
            # Informations de localisation
            location_info = self._extract_location_info(location)
            
            # Création de l'offre
            offer = JobOffer(
                external_id=external_id,
                source_site=self.site_name,
                title=title,
                company_name=company_name,
                location=location_info.get('location', location),
                city=location_info.get('city'),
                region=location_info.get('region'),
                postal_code=location_info.get('postal_code'),
                remote_work=location_info.get('remote_work', False),
                job_type=job_type,
                salary_min=salary_min,
                salary_max=salary_max,
                salary_currency="EUR",
                description=description,
                skills_required=skills,
                url=url,
                published_date=published_date,
                raw_data={
                    'html': html,
                    'scraped_at': datetime.utcnow().isoformat(),
                }
            )
            
            return offer
            
        except Exception as e:
            logger.error(f"Error parsing LinkedIn job offer: {e}")
            return None
            
    def _extract_external_id(self, url: str) -> str:
        """Extrait l'ID externe depuis l'URL."""
        # LinkedIn utilise des IDs dans l'URL
        match = re.search(r'/jobs/view/(\d+)', url)
        if match:
            return match.group(1)
            
        # Fallback sur l'URL complète
        return url.split('/')[-1]
        
    def _parse_date(self, date_text: str) -> Optional[datetime]:
        """Parse la date de publication."""
        import re
        from dateutil import parser
        
        # Patterns de date LinkedIn
        patterns = [
            r'il y a (\d+) jour',
            r'il y a (\d+) heures',
            r'il y a (\d+) minutes',
            r'(\d+) jour',
            r'(\d+) heures',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, date_text.lower())
            if match:
                try:
                    value = int(match.group(1))
                    now = datetime.now()
                    
                    if 'jour' in pattern:
                        return now.replace(hour=0, minute=0, second=0, microsecond=0)
                    elif 'heure' in pattern:
                        return now.replace(minute=0, second=0, microsecond=0)
                    elif 'minute' in pattern:
                        return now.replace(second=0, microsecond=0)
                except ValueError:
                    continue
                    
        # Fallback sur le parsing automatique
        try:
            return parser.parse(date_text, fuzzy=True)
        except:
            return None
            
    def _extract_job_type(self, description: str) -> Optional[str]:
        """Extrait le type de contrat."""
        if not description:
            return None
            
        description_lower = description.lower()
        
        if any(word in description_lower for word in ['cdi', 'contrat à durée indéterminée']):
            return 'CDI'
        elif any(word in description_lower for word in ['cdd', 'contrat à durée déterminée']):
            return 'CDD'
        elif any(word in description_lower for word in ['stage', 'stagiare', 'internship']):
            return 'Stage'
        elif any(word in description_lower for word in ['freelance', 'freelance', 'indépendant']):
            return 'Freelance'
        elif any(word in description_lower for word in ['intérim', 'temporaire', 'temporary']):
            return 'Intérim'
            
        return None
        
    def _extract_skills(self, description: str) -> List[str]:
        """Extrait les compétences requises."""
        if not description:
            return []
            
        # Liste de compétences communes
        common_skills = [
            'Python', 'JavaScript', 'Java', 'C++', 'C#', 'PHP', 'Ruby', 'Go',
            'React', 'Angular', 'Vue.js', 'Node.js', 'Django', 'Flask', 'Laravel',
            'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch',
            'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP',
            'Git', 'Jenkins', 'CI/CD', 'Agile', 'Scrum',
            'Machine Learning', 'AI', 'Data Science', 'Analytics',
            'French', 'English', 'Communication', 'Teamwork',
        ]
        
        found_skills = []
        description_lower = description.lower()
        
        for skill in common_skills:
            if skill.lower() in description_lower:
                found_skills.append(skill)
                
        return found_skills