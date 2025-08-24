"""LinkedIn job trends scraper for emerging skills and roles"""

import re
from typing import Dict, List
from collections import Counter
from bs4 import BeautifulSoup
from loguru import logger

from .base import BaseScraper


class LinkedInJobScraper(BaseScraper):
    """Scrape job trends from LinkedIn public data"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.job_search_urls = [
            # Public job search pages for trending tech roles
            "https://www.linkedin.com/jobs/search/?keywords=artificial%20intelligence",
            "https://www.linkedin.com/jobs/search/?keywords=machine%20learning",
            "https://www.linkedin.com/jobs/search/?keywords=blockchain",
            "https://www.linkedin.com/jobs/search/?keywords=web3",
            "https://www.linkedin.com/jobs/search/?keywords=quantum%20computing",
            "https://www.linkedin.com/jobs/search/?keywords=metaverse",
            "https://www.linkedin.com/jobs/search/?keywords=cybersecurity",
            "https://www.linkedin.com/jobs/search/?keywords=data%20science"
        ]
        
        # Alternative job boards for trend analysis
        self.alternative_sources = [
            "https://remoteok.io/remote-dev-jobs",
            "https://weworkremotely.com/categories/remote-programming-jobs",
            "https://news.ycombinator.com/jobs"
        ]
    
    async def scrape(self) -> List[Dict[str, any]]:
        """Scrape job trends"""
        all_trends = []
        
        # Scrape LinkedIn alternatives (public data)
        for url in self.alternative_sources:
            try:
                trends = await self._scrape_job_board(url)
                all_trends.extend(trends)
            except Exception as e:
                logger.error(f"Error scraping {url}: {e}")
        
        # Process and analyze trends
        analyzed_trends = self._analyze_job_trends(all_trends)
        
        return analyzed_trends
    
    async def _scrape_job_board(self, url: str) -> List[Dict]:
        """Scrape job data from various boards"""
        html = await self.fetch(url)
        soup = BeautifulSoup(html, 'html.parser')
        
        jobs = []
        
        if "remoteok.io" in url:
            jobs = self._parse_remoteok(soup)
        elif "weworkremotely.com" in url:
            jobs = self._parse_weworkremotely(soup)
        elif "ycombinator.com" in url:
            jobs = self._parse_hackernews_jobs(soup)
        elif "stackoverflow.com" in url:
            jobs = self._parse_stackoverflow_jobs(soup)
        
        return jobs
    
    def _parse_remoteok(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse RemoteOK job listings"""
        jobs = []
        
        job_listings = soup.find_all('tr', class_='job')
        for listing in job_listings[:50]:  # Top 50 jobs
            try:
                # Extract job title
                title_elem = listing.find('h2', class_='job-title')
                if not title_elem:
                    continue
                
                title = title_elem.text.strip()
                
                # Extract tags/skills
                tags = []
                tag_elements = listing.find_all('a', class_='tag')
                for tag in tag_elements:
                    tags.append(tag.text.strip().lower())
                
                # Extract company
                company_elem = listing.find('h3', class_='company')
                company = company_elem.text.strip() if company_elem else ''
                
                jobs.append({
                    'title': title,
                    'company': company,
                    'skills': tags,
                    'source': 'remoteok',
                    'keywords': self.extract_keywords(f"{title} {' '.join(tags)}")
                })
                
            except Exception as e:
                logger.debug(f"Error parsing job: {e}")
        
        return jobs
    
    def _parse_weworkremotely(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse WeWorkRemotely listings"""
        jobs = []
        
        job_listings = soup.find_all('li', class_='feature')
        for listing in job_listings[:30]:
            try:
                # Extract title
                title_elem = listing.find('span', class_='title')
                if not title_elem:
                    continue
                
                title = title_elem.text.strip()
                
                # Extract company
                company_elem = listing.find('span', class_='company')
                company = company_elem.text.strip() if company_elem else ''
                
                # Extract skills from title
                skills = self._extract_skills_from_title(title)
                
                jobs.append({
                    'title': title,
                    'company': company,
                    'skills': skills,
                    'source': 'weworkremotely',
                    'keywords': self.extract_keywords(title)
                })
                
            except Exception as e:
                logger.debug(f"Error parsing job: {e}")
        
        return jobs
    
    def _parse_angellist(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse AngelList startup jobs"""
        # Note: AngelList requires more complex parsing
        # This is a simplified version
        jobs = []
        
        # Look for job-related content
        job_sections = soup.find_all('div', class_=re.compile(r'job|role|position'))
        
        for section in job_sections[:20]:
            text = section.text.strip()
            if text:
                # Extract potential job titles and skills
                skills = self._extract_skills_from_title(text)
                if skills:
                    jobs.append({
                        'title': text[:100],
                        'skills': skills,
                        'source': 'angellist',
                        'keywords': self.extract_keywords(text)
                    })
        
        return jobs
    
    def _parse_hackernews_jobs(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse HackerNews Who's Hiring"""
        jobs = []
        
        # Find job postings
        comments = soup.find_all('span', class_='commtext')
        
        for comment in comments[:50]:
            text = comment.text.strip()
            
            # Look for job-related keywords
            if any(keyword in text.lower() for keyword in ['hiring', 'looking for', 'engineer', 'developer']):
                # Extract skills and technologies
                skills = self._extract_tech_skills(text)
                
                if skills:
                    jobs.append({
                        'description': text[:200],
                        'skills': skills,
                        'source': 'hackernews',
                        'keywords': self.extract_keywords(text)
                    })
        
        return jobs
    
    def _extract_skills_from_title(self, title: str) -> List[str]:
        """Extract technical skills from job title"""
        skills = []
        
        # Common tech skills and frameworks
        tech_terms = [
            'python', 'javascript', 'react', 'vue', 'angular', 'node',
            'golang', 'rust', 'kubernetes', 'docker', 'aws', 'gcp',
            'machine learning', 'ai', 'blockchain', 'web3', 'defi',
            'data science', 'devops', 'cloud', 'microservices',
            'typescript', 'graphql', 'postgresql', 'mongodb',
            'tensorflow', 'pytorch', 'nlp', 'computer vision'
        ]
        
        title_lower = title.lower()
        for term in tech_terms:
            if term in title_lower:
                skills.append(term)
        
        return skills
    
    def _extract_tech_skills(self, text: str) -> List[str]:
        """Extract technical skills from job description"""
        # Use regex to find technology mentions
        tech_pattern = r'\b(?:Python|JavaScript|React|Vue|Angular|Node\.?js|Go|Rust|Kubernetes|Docker|AWS|GCP|Azure|ML|AI|Blockchain|Web3|DeFi|NFT|Solidity|Ethereum|TypeScript|GraphQL|PostgreSQL|MongoDB|Redis|Kafka|Elasticsearch|TensorFlow|PyTorch|Scikit-learn|NLP|CV|AR|VR|IoT|5G|Quantum|WASM|WebAssembly|Svelte|Next\.?js|Nuxt|FastAPI|Django|Flask|Rails|Laravel|Spring|\.NET|Unity|Unreal|Flutter|Swift|Kotlin|Dart)\b'
        
        matches = re.findall(tech_pattern, text, re.IGNORECASE)
        
        # Normalize and deduplicate
        skills = list(set(match.lower() for match in matches))
        
        return skills
    
    def _analyze_job_trends(self, jobs: List[Dict]) -> List[Dict]:
        """Analyze job data for emerging trends"""
        # Count skill frequencies
        skill_counter = Counter()
        keyword_counter = Counter()
        
        for job in jobs:
            # Count skills
            for skill in job.get('skills', []):
                skill_counter[skill] += 1
            
            # Count keywords
            for keyword in job.get('keywords', []):
                if len(keyword) > 3:  # Filter short words
                    keyword_counter[keyword] += 1
        
        # Identify emerging combinations
        skill_pairs = Counter()
        for job in jobs:
            skills = job.get('skills', [])
            if len(skills) >= 2:
                # Count skill pairs
                for i in range(len(skills)):
                    for j in range(i + 1, len(skills)):
                        pair = tuple(sorted([skills[i], skills[j]]))
                        skill_pairs[pair] += 1
        
        # Create trend list
        trends = []
        
        # Top individual skills
        for skill, count in skill_counter.most_common(50):
            trends.append({
                'term': skill,
                'type': 'job_skill',
                'frequency': count,
                'source': 'job_boards',
                'trend_score': count / len(jobs) if jobs else 0,
                'keywords': [skill]
            })
        
        # Emerging skill combinations
        for (skill1, skill2), count in skill_pairs.most_common(20):
            if count >= 3:  # Minimum threshold
                trends.append({
                    'term': f"{skill1}-{skill2}",
                    'type': 'skill_combination',
                    'frequency': count,
                    'source': 'job_boards',
                    'trend_score': count / len(jobs) if jobs else 0,
                    'keywords': [skill1, skill2]
                })
        
        # Emerging keywords
        for keyword, count in keyword_counter.most_common(30):
            if keyword not in skill_counter and count >= 5:
                trends.append({
                    'term': keyword,
                    'type': 'emerging_keyword',
                    'frequency': count,
                    'source': 'job_boards',
                    'trend_score': count / len(jobs) if jobs else 0,
                    'keywords': [keyword]
                })
        
        return trends
    
    def _parse_stackoverflow_jobs(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse StackOverflow job listings"""
        jobs = []
        
        job_listings = soup.find_all('div', class_='job')
        for listing in job_listings[:30]:
            try:
                # Extract job title
                title_elem = listing.find('h2', class_='job-title')
                if not title_elem:
                    continue
                
                title = title_elem.text.strip()
                
                # Extract company
                company_elem = listing.find('span', class_='company')
                company = company_elem.text.strip() if company_elem else ''
                
                # Extract skills from title and description
                skills = self._extract_skills_from_title(title)
                
                jobs.append({
                    'title': title,
                    'company': company,
                    'skills': skills,
                    'source': 'stackoverflow',
                    'keywords': self.extract_keywords(title)
                })
                
            except Exception as e:
                logger.debug(f"Error parsing StackOverflow job: {e}")
        
        return jobs