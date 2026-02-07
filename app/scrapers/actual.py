"""Scraper pour Actual (intérim)."""

import re
from typing import List, Dict, Any, Optional
from urllib.parse import urlencode, urljoin
from datetime import datetime

from app.scrapers.base import BaseScraper, ScrapingResult
from app.models.job_offer import JobOffer
from loguru import logger


class ActualScraper(BaseScraper):
    """Scraper pour Actual (intérim)."""
    
    def __init__(self):
        super().__init__("actual")
        self.base_url = "https://www.groupeactual.eu"
        self.search_url = "https://www.groupeactual.eu/offre-emploi"
        
    async def scrape_jobs(self, search_terms: List[str], **filters) -> ScrapingResult:
        """Scrape les offres Actual."""
        start_time = datetime.now()
        offers_found = 0
        new_offers = 0
        duplicates = 0
        errors = 0
        
        try:
            session_id = await self.start_session(search_terms, **filters)
            
            for search_term in search_terms:
                logger.info(f"Scraping Actual for: {search_term}")

                # Mapping des filtres vers les paramètres GET groupeactual.eu
                location = filters.get('location', 'France')
                if location and 'France' not in location:
                    # Le site attend souvent "Ville, France"
                    location = f"{location}, France"

                # Distance par défaut 50km si non précisé
                distance = str(filters.get('radius', 50))

                # Expérience: mappage simple vers un range min;max
                exp = filters.get('experience')
                if isinstance(exp, str):
                    exp = exp.lower()
                if exp in ("junior", "debutant", "débutant"):
                    niveau_experience = "0;3"
                elif exp in ("confirme", "confirmé", "middle"):
                    niveau_experience = "2;7"
                elif exp in ("senior", "experimente", "expérimenté"):
                    niveau_experience = "5;10"
                else:
                    niveau_experience = "0;10"

                # Salaire min/max
                salary_min = filters.get('salary_min', 0)
                salary_max = filters.get('salary_max', 100000)
                remunerations = f"{int(salary_min)};{int(salary_max)}"

                # Tags (IT). On force le tag IT si demandé
                tags = filters.get('tags', [])
                # Ajoute le tag IT si non présent et que la recherche est orientée IT
                it_tag = "professions:3240"
                if it_tag not in tags and (
                    'informatique' in search_term.lower()
                    or 'développeur' in search_term.lower()
                    or 'programmeur' in search_term.lower()
                    or 'ingénieur' in search_term.lower()
                ):
                    tags = [*tags, it_tag]

                # Contrat (si possible à mapper finement plus tard)
                contract_type = filters.get('contract_type', '')

                params = {
                    'keywords': search_term,
                    'adresse': location,
                    'distance': distance,
                    'tags[]': tags,  # nécessite urlencode(..., doseq=True)
                    'niveau-experience': niveau_experience,
                    'informations[remunerations]': remunerations,
                    'relations[besoin][contrat][debut]': contract_type,
                    'order': '',
                    'limit': '',
                    'page': 1,
                }
                
                page = 1
                max_pages = filters.get('max_pages', 10)
                
                while page <= max_pages:
                    params['page'] = page
                    url = f"{self.search_url}?{urlencode(params, doseq=True)}"
                    
                    logger.info(f"Fetching page {page}: {url}")
                    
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
            logger.error(f"Error in Actual scraping: {e}")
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
        
        # Recherche des liens d'offres Actual (nouvelles et anciennes classes)
        job_cards = soup.find_all('div', class_='job-item')
        if not job_cards:
            job_cards = soup.find_all('div', class_='job-card')
        
        for card in job_cards:
            # Essaye d'abord le schéma h3.job-title a
            link_elem = card.find('h3', class_='job-title')
            if link_elem:
                link_elem = link_elem.find('a', href=True)
            # Sinon, prend le premier lien de la carte
            if not link_elem:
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
        """Parse une offre d'emploi Actual."""
        from bs4 import BeautifulSoup
        import re
        
        html = raw_data.get('html', '')
        url = raw_data.get('url', '')
        
        if not html or not url:
            return None
            
        soup = BeautifulSoup(html, 'html.parser')
        
        try:
            # Titre (nouvelle structure: h1 principal)
            title_elem = soup.find('h1')
            title = self._clean_text(title_elem.get_text()) if title_elem else ""
            
            if not title:
                return None
                
            # Entreprise (peut être affichée dans un bloc "Qui recrute ?")
            company_name = ""
            company_block = soup.find(string=re.compile(r"Qui recrute", re.IGNORECASE))
            if company_block:
                agency = soup.find('div', string=re.compile(r"Actual|Leader|Ergalis|ESUP|ACTUAL", re.IGNORECASE))
                if agency:
                    company_name = self._clean_text(agency.get_text())
            if not company_name:
                company_elem = soup.find('div', class_='job-company')
                if company_elem:
                    company_name = self._clean_text(company_elem.get_text())
                        
            # Bandeau d'infos (ville, contrat, durée, temps, salaire)
            header_text = " ".join(el.get_text(separator=" ") for el in soup.select('h1 ~ *'))
            header_text = self._clean_text(header_text)
            location = ""
            contract_type = None
            job_type = None
            salary_min, salary_max = None, None
            published_date = None
            
            # Localisation: repère code postal + ville
            postal_match = re.search(r"\b(\d{5})\b\s+([A-ZÉÈÎÂÙÔ\-\s]+)", header_text)
            if postal_match:
                location = f"{postal_match.group(1)} {postal_match.group(2).title()}"
            else:
                # fallback
                loc_elem = soup.find('div', string=re.compile(r"\b\d{5}\b"))
                if loc_elem:
                    location = self._clean_text(loc_elem.get_text())
                
            # Description
            description_elem = soup.find('div', class_='job-description')
            description = self._clean_text(description_elem.get_text()) if description_elem else ""
            
            # Salaire: formats type "3000 / Mois" ou "2058 / Heure"
            salary_text = None
            salary_block = soup.find(string=re.compile(r"/\s*(Mois|Heure|An)", re.IGNORECASE))
            if salary_block:
                salary_text = salary_block if isinstance(salary_block, str) else salary_block.get_text()
            if not salary_text:
                salary_elem = soup.find('div', class_='job-salary')
                salary_text = salary_elem.get_text() if salary_elem else None
            if salary_text:
                # normalise: remplace " / " par " € " pour réutiliser _extract_salary
                norm_text = re.sub(r"\s*/\s*(Mois|Heure|An)", "€", salary_text)
                salary_min, salary_max = self._extract_salary(norm_text)
                
            # Date de publication
            date_elem = soup.find('div', class_='job-date')
            if date_elem:
                date_text = date_elem.get_text()
                published_date = self._parse_date(date_text)
                
            # Type/contrat: détecte CDD/CDI/Intérim/Durée dans le header
            contract_match = re.search(r"\b(CDI|CDD|Intérim|Contrat de travail temporaire)\b", header_text, re.IGNORECASE)
            if contract_match:
                job_type = contract_match.group(1).upper()
                contract_type = "Temps plein" if re.search(r"Temps\s+plein", header_text, re.IGNORECASE) else None
            
            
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
                contract_type=contract_type,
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
            logger.error(f"Error parsing Actual job offer: {e}")
            return None
            
    def _extract_external_id(self, url: str) -> str:
        """Extrait l'ID externe depuis l'URL."""
        # Actual utilise des IDs dans l'URL (variantes: /offre/123 ou /offres/123)
        match = re.search(r'/offres?/(\d+)', url)
        if match:
            return match.group(1)
            
        # Fallback sur l'URL complète
        return url.split('/')[-1]
        
    def _parse_date(self, date_text: str) -> Optional[datetime]:
        """Parse la date de publication."""
        import re
        from dateutil import parser
        
        # Patterns de date Actual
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