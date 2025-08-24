"""Wikipedia changes scraper for emerging concepts"""

import re
from datetime import datetime, timedelta
from typing import Dict, List
from collections import Counter
from bs4 import BeautifulSoup
from loguru import logger

from .base import BaseScraper


class WikipediaChangeScraper(BaseScraper):
    """Monitor Wikipedia for emerging topics and concepts"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.categories = [
            'Technology', 'Internet', 'Computing', 'Software',
            'Artificial_intelligence', 'Cryptocurrencies',
            'Biotechnology', 'Robotics', 'Space_technology'
        ]
        
    async def scrape(self) -> List[Dict[str, any]]:
        """Scrape Wikipedia changes and new articles"""
        all_trends = []
        
        # Get recent changes
        recent_changes = await self._get_recent_changes()
        all_trends.extend(recent_changes)
        
        # Get new articles
        new_articles = await self._get_new_articles()
        all_trends.extend(new_articles)
        
        # Get trending articles
        trending = await self._get_trending_articles()
        all_trends.extend(trending)
        
        # Analyze for patterns
        analyzed = self._analyze_wikipedia_trends(all_trends)
        
        return analyzed
    
    async def _get_recent_changes(self) -> List[Dict]:
        """Get recent changes in tech categories"""
        changes = []
        
        for category in self.categories:
            try:
                # Use Wikipedia API for recent changes
                url = f"https://en.wikipedia.org/w/api.php?action=query&list=recentchanges&rcnamespace=0&rclimit=50&rcprop=title|timestamp|comment&format=json&rctoponly=1&rcdir=older&rcstart={datetime.now().isoformat()}&rcend={(datetime.now() - timedelta(days=2)).isoformat()}"
                
                # For now, use a simpler approach with category pages
                category_url = f"https://en.wikipedia.org/wiki/Category:{category}"
                html = await self.fetch(category_url)
                soup = BeautifulSoup(html, 'html.parser')
                
                # Extract page links from category
                pages = soup.find_all('a', href=re.compile(r'^/wiki/(?!Category:|File:|Special:)'))
                
                for page in pages[:20]:  # Top 20 pages
                    title = page.text.strip()
                    if title and not title.startswith('List of'):
                        changes.append({
                            'title': title,
                            'category': category,
                            'type': 'category_page',
                            'keywords': self.extract_keywords(title)
                        })
                        
            except Exception as e:
                logger.error(f"Error fetching category {category}: {e}")
        
        return changes
    
    async def _get_new_articles(self) -> List[Dict]:
        """Get newly created articles"""
        new_articles = []
        
        try:
            # Special page for new pages
            url = "https://en.wikipedia.org/wiki/Special:NewPages"
            html = await self.fetch(url)
            soup = BeautifulSoup(html, 'html.parser')
            
            # Parse new pages list
            entries = soup.find_all('li', class_='mw-changeslist-line')
            
            for entry in entries[:30]:
                # Extract article title
                link = entry.find('a', class_='mw-changeslist-title')
                if link:
                    title = link.text.strip()
                    
                    # Filter for tech-related
                    if self._is_tech_related(title):
                        new_articles.append({
                            'title': title,
                            'type': 'new_article',
                            'created': datetime.now().isoformat(),
                            'keywords': self.extract_keywords(title)
                        })
                        
        except Exception as e:
            logger.error(f"Error fetching new articles: {e}")
        
        return new_articles
    
    async def _get_trending_articles(self) -> List[Dict]:
        """Get trending Wikipedia articles"""
        trending = []
        
        try:
            # Wikipedia pageviews API alternative
            url = "https://en.wikipedia.org/wiki/Wikipedia:Popular_pages"
            html = await self.fetch(url)
            soup = BeautifulSoup(html, 'html.parser')
            
            # Look for trending topics
            tables = soup.find_all('table', class_='wikitable')
            
            for table in tables[:2]:
                rows = table.find_all('tr')
                for row in rows[1:20]:  # Skip header, get top 20
                    cells = row.find_all('td')
                    if cells:
                        link = cells[0].find('a')
                        if link:
                            title = link.text.strip()
                            if self._is_tech_related(title):
                                trending.append({
                                    'title': title,
                                    'type': 'trending_article',
                                    'keywords': self.extract_keywords(title)
                                })
                                
        except Exception as e:
            logger.error(f"Error fetching trending articles: {e}")
        
        # Alternative: Check tech portals
        tech_portals = [
            "https://en.wikipedia.org/wiki/Portal:Technology",
            "https://en.wikipedia.org/wiki/Portal:Internet",
            "https://en.wikipedia.org/wiki/Portal:Science"
        ]
        
        for portal_url in tech_portals:
            try:
                html = await self.fetch(portal_url)
                soup = BeautifulSoup(html, 'html.parser')
                
                # Extract featured/recent articles
                links = soup.find_all('a', href=re.compile(r'^/wiki/'))[:10]
                
                for link in links:
                    title = link.text.strip()
                    if title and len(title) > 3:
                        trending.append({
                            'title': title,
                            'type': 'portal_featured',
                            'portal': portal_url.split('/')[-1],
                            'keywords': self.extract_keywords(title)
                        })
                        
            except Exception as e:
                logger.debug(f"Error fetching portal {portal_url}: {e}")
        
        return trending
    
    def _is_tech_related(self, title: str) -> bool:
        """Check if title is tech-related"""
        tech_keywords = [
            'tech', 'software', 'app', 'digital', 'cyber', 'data',
            'ai', 'ml', 'algorithm', 'computer', 'internet', 'web',
            'crypto', 'blockchain', 'quantum', 'robot', 'automat',
            'virtual', 'augmented', 'artificial', 'machine',
            'neural', 'deep learning', 'startup', 'platform',
            'framework', 'protocol', 'network', 'cloud', 'server'
        ]
        
        title_lower = title.lower()
        return any(keyword in title_lower for keyword in tech_keywords)
    
    def _analyze_wikipedia_trends(self, articles: List[Dict]) -> List[Dict]:
        """Analyze Wikipedia data for trends"""
        # Count keywords and patterns
        keyword_counter = Counter()
        title_words = Counter()
        new_concepts = []
        
        for article in articles:
            # Count keywords
            for keyword in article.get('keywords', []):
                if len(keyword) > 3:
                    keyword_counter[keyword] += 1
            
            # Analyze titles
            title = article.get('title', '')
            words = title.lower().split()
            for word in words:
                if len(word) > 3 and word.isalpha():
                    title_words[word] += 1
            
            # Track new concepts
            if article.get('type') == 'new_article':
                new_concepts.append({
                    'concept': title,
                    'keywords': article.get('keywords', [])
                })
        
        # Build trends
        trends = []
        
        # High-frequency keywords
        for keyword, count in keyword_counter.most_common(50):
            if count >= 3:
                trends.append({
                    'term': keyword,
                    'type': 'wikipedia_keyword',
                    'frequency': count,
                    'source': 'wikipedia',
                    'trend_score': count / len(articles) if articles else 0,
                    'keywords': [keyword]
                })
        
        # Emerging concepts (new articles)
        for concept in new_concepts[:20]:
            trends.append({
                'term': concept['concept'],
                'type': 'new_wikipedia_concept',
                'source': 'wikipedia',
                'trend_score': 0.8,  # High score for new concepts
                'keywords': concept['keywords'],
                'signal': 'new_article_created'
            })
        
        # Common title patterns
        title_patterns = self._extract_title_patterns(articles)
        for pattern in title_patterns:
            trends.append({
                'term': pattern['pattern'],
                'type': 'wikipedia_pattern',
                'frequency': pattern['count'],
                'source': 'wikipedia',
                'trend_score': pattern['count'] / len(articles) if articles else 0,
                'keywords': pattern['keywords'],
                'examples': pattern['examples'][:3]
            })
        
        return trends
    
    def _extract_title_patterns(self, articles: List[Dict]) -> List[Dict]:
        """Extract common patterns from article titles"""
        patterns = []
        
        # Look for compound terms
        compound_terms = Counter()
        
        for article in articles:
            title = article.get('title', '')
            
            # Extract compound terms (e.g., "Quantum Computing")
            words = title.split()
            if len(words) == 2:
                compound = title.lower()
                compound_terms[compound] += 1
            
            # Extract "X for Y" patterns
            if ' for ' in title:
                pattern = re.sub(r'^\w+', 'X', title)
                pattern = re.sub(r'\w+$', 'Y', pattern)
                compound_terms[pattern] += 1
        
        # Convert to pattern list
        for term, count in compound_terms.most_common(10):
            if count >= 2:
                patterns.append({
                    'pattern': term,
                    'count': count,
                    'keywords': term.split(),
                    'examples': [a['title'] for a in articles if term in a.get('title', '').lower()]
                })
        
        return patterns