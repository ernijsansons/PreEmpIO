"""Twitter/X trend scraper without API"""

import re
from typing import Dict, List
from bs4 import BeautifulSoup
from loguru import logger

from .base import BaseScraper


class TwitterTrendScraper(BaseScraper):
    """Scrape Twitter/X trends from public pages"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.trend_urls = [
            "https://trends24.in/united-states/",
            "https://trends24.in/united-kingdom/",
            "https://trends24.in/canada/",
            "https://getdaytrends.com/united-states/",
            "https://trendogate.com/placebydate/23424977/2024-01-01"  # US trends
        ]
    
    async def scrape(self) -> List[Dict[str, any]]:
        """Scrape trending topics from Twitter"""
        all_trends = []
        
        for url in self.trend_urls:
            try:
                trends = await self._scrape_trend_site(url)
                all_trends.extend(trends)
            except Exception as e:
                logger.error(f"Error scraping {url}: {e}")
        
        # Deduplicate and process
        unique_trends = self._process_trends(all_trends)
        
        return unique_trends
    
    async def _scrape_trend_site(self, url: str) -> List[Dict[str, any]]:
        """Scrape trends from a specific site"""
        html = await self.fetch(url)
        soup = BeautifulSoup(html, 'html.parser')
        
        trends = []
        
        if "trends24.in" in url:
            # Parse trends24.in format
            trend_cards = soup.find_all('div', class_='trend-card')
            for card in trend_cards:
                trend_items = card.find_all('a')
                for item in trend_items:
                    trend_text = item.text.strip()
                    if trend_text and not trend_text.startswith('#'):
                        trends.append({
                            'term': self._clean_trend(trend_text),
                            'source': 'twitter',
                            'type': 'trending'
                        })
        
        elif "getdaytrends.com" in url:
            # Parse getdaytrends format
            trend_items = soup.find_all('tr', class_='trends')
            for item in trend_items:
                link = item.find('a')
                if link:
                    trend_text = link.text.strip()
                    volume = item.find('td', class_='trends-volume')
                    trends.append({
                        'term': self._clean_trend(trend_text),
                        'source': 'twitter',
                        'type': 'trending',
                        'volume': self._parse_volume(volume.text if volume else '0')
                    })
        
        elif "trendogate.com" in url:
            # Parse trendogate format
            trend_list = soup.find_all('div', class_='trend-name')
            for item in trend_list:
                trend_text = item.text.strip()
                trends.append({
                    'term': self._clean_trend(trend_text),
                    'source': 'twitter',
                    'type': 'trending'
                })
        
        return trends
    
    def _clean_trend(self, text: str) -> str:
        """Clean trend text"""
        # Remove hashtags
        text = text.replace('#', '')
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s-]', '', text)
        
        # Convert to lowercase and strip
        return text.lower().strip()
    
    def _parse_volume(self, volume_text: str) -> int:
        """Parse volume text to number"""
        if not volume_text:
            return 0
        
        # Remove commas and K/M suffixes
        volume_text = volume_text.replace(',', '').replace('+', '')
        
        if 'K' in volume_text:
            return int(float(volume_text.replace('K', '')) * 1000)
        elif 'M' in volume_text:
            return int(float(volume_text.replace('M', '')) * 1000000)
        else:
            try:
                return int(volume_text)
            except:
                return 0
    
    def _process_trends(self, trends: List[Dict]) -> List[Dict]:
        """Process and deduplicate trends"""
        # Group by term
        trend_map = {}
        
        for trend in trends:
            term = trend['term']
            if term not in trend_map:
                trend_map[term] = {
                    'term': term,
                    'source': 'twitter',
                    'mentions': 1,
                    'max_volume': trend.get('volume', 0),
                    'keywords': self.extract_keywords(term)
                }
            else:
                trend_map[term]['mentions'] += 1
                trend_map[term]['max_volume'] = max(
                    trend_map[term]['max_volume'],
                    trend.get('volume', 0)
                )
        
        # Convert to list and sort by relevance
        processed = list(trend_map.values())
        processed.sort(key=lambda x: (x['mentions'], x['max_volume']), reverse=True)
        
        # Add relevance score
        for i, trend in enumerate(processed):
            trend['relevance_score'] = 1.0 - (i / len(processed))
        
        return processed[:100]  # Top 100 trends


class TwitterHashtagScraper(BaseScraper):
    """Scrape specific hashtags for emerging trends"""
    
    def __init__(self, hashtags: List[str] = None, **kwargs):
        super().__init__(**kwargs)
        self.hashtags = hashtags or [
            'startup', 'ai', 'tech', 'crypto', 'web3',
            'saas', 'nocode', 'defi', 'nft', 'metaverse'
        ]
    
    async def scrape(self) -> List[Dict[str, any]]:
        """Scrape hashtag data"""
        all_data = []
        
        for hashtag in self.hashtags:
            try:
                data = await self._scrape_hashtag(hashtag)
                all_data.extend(data)
            except Exception as e:
                logger.error(f"Error scraping #{hashtag}: {e}")
        
        return self._analyze_hashtag_trends(all_data)
    
    async def _scrape_hashtag(self, hashtag: str) -> List[Dict]:
        """Scrape data for a specific hashtag"""
        # Use alternative sources for hashtag data
        urls = [
            f"https://www.hashtags.org/analytics/{hashtag}/",
            f"https://top-hashtags.com/hashtag/{hashtag}/"
        ]
        
        hashtag_data = []
        
        for url in urls:
            try:
                html = await self.fetch(url)
                soup = BeautifulSoup(html, 'html.parser')
                
                # Extract related hashtags and trends
                related = self._extract_related_hashtags(soup)
                
                for item in related:
                    hashtag_data.append({
                        'parent_hashtag': hashtag,
                        'related_term': item,
                        'source': 'twitter_hashtag',
                        'keywords': self.extract_keywords(item)
                    })
                    
            except Exception as e:
                logger.debug(f"Could not fetch {url}: {e}")
        
        return hashtag_data
    
    def _extract_related_hashtags(self, soup: BeautifulSoup) -> List[str]:
        """Extract related hashtags from page"""
        related = []
        
        # Look for related hashtag sections
        for tag in soup.find_all(['a', 'span'], text=re.compile(r'#\w+')):
            hashtag = tag.text.strip()
            if hashtag.startswith('#'):
                cleaned = hashtag[1:].lower()
                if cleaned and cleaned not in related:
                    related.append(cleaned)
        
        return related[:20]  # Top 20 related
    
    def _analyze_hashtag_trends(self, data: List[Dict]) -> List[Dict]:
        """Analyze hashtag data for trends"""
        # Count occurrences of related terms
        term_counts = {}
        
        for item in data:
            term = item['related_term']
            if term not in term_counts:
                term_counts[term] = {
                    'term': term,
                    'count': 0,
                    'parents': [],
                    'keywords': item['keywords']
                }
            term_counts[term]['count'] += 1
            term_counts[term]['parents'].append(item['parent_hashtag'])
        
        # Convert to list and sort
        trends = list(term_counts.values())
        trends.sort(key=lambda x: x['count'], reverse=True)
        
        # Calculate trend score
        for trend in trends:
            trend['trend_score'] = trend['count'] / len(self.hashtags)
            trend['source'] = 'twitter_hashtag_analysis'
        
        return trends[:50]  # Top 50 emerging hashtags