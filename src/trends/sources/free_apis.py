"""Additional free API sources for trend detection"""

import asyncio
import aiohttp
from datetime import datetime
from typing import Dict, List
from loguru import logger

from ..base import TrendSource, TrendSignal


class CoinGeckoTrendSource(TrendSource):
    """CoinGecko crypto trends - FREE API (50 calls/min)"""
    
    def __init__(self):
        super().__init__("coingecko")
        self.base_url = "https://api.coingecko.com/api/v3"
        self.rate_limit = 1.2  # seconds between calls (50/min limit)
        self.last_call = 0
    
    async def _rate_limit_wait(self):
        """Enforce rate limiting"""
        import time
        elapsed = time.time() - self.last_call
        if elapsed < self.rate_limit:
            await asyncio.sleep(self.rate_limit - elapsed)
        self.last_call = time.time()
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch crypto trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            # Get trending coins
            await self._rate_limit_wait()
            
            try:
                url = f"{self.base_url}/search/trending"
                async with session.get(url) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        
                        for coin in data.get('coins', []):
                            item = coin['item']
                            
                            # Check if matches any search terms
                            for term in terms:
                                if term.lower() in item['name'].lower() or term.lower() in item['symbol'].lower():
                                    
                                    # Get market data
                                    await self._rate_limit_wait()
                                    market_url = f"{self.base_url}/coins/{item['id']}"
                                    
                                    try:
                                        async with session.get(market_url) as market_resp:
                                            if market_resp.status == 200:
                                                market_data = await market_resp.json()
                                                
                                                # Calculate momentum based on price change
                                                price_change = market_data.get('market_data', {}).get('price_change_percentage_7d', 0)
                                                momentum = min(abs(price_change) / 100, 1.0)
                                                
                                                signals.append(TrendSignal(
                                                    term=term,
                                                    source=self.name,
                                                    strength=momentum,
                                                    timestamp=datetime.now(),
                                                    metadata={
                                                        'coin': item['name'],
                                                        'symbol': item['symbol'],
                                                        'market_cap_rank': item.get('market_cap_rank', 0),
                                                        'price_change_7d': price_change,
                                                        'trending_rank': coin.get('score', 0)
                                                    }
                                                ))
                                    except:
                                        pass
                                        
            except Exception as e:
                logger.error(f"Error fetching CoinGecko data: {e}")
        
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending crypto projects"""
        discovered = set()
        
        async with aiohttp.ClientSession() as session:
            await self._rate_limit_wait()
            
            try:
                # Get trending searches
                url = f"{self.base_url}/search/trending"
                async with session.get(url) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        
                        # Extract coin names and symbols
                        for coin in data.get('coins', []):
                            item = coin['item']
                            discovered.add(item['symbol'].lower())
                            discovered.add(item['name'].lower().replace(' ', ''))
                            
                            # Extract keywords from name
                            words = item['name'].lower().split()
                            discovered.update(w for w in words if len(w) > 3)
                            
            except Exception as e:
                logger.error(f"Error discovering CoinGecko trends: {e}")
        
        return list(discovered)[:limit]


class OpenAlexTrendSource(TrendSource):
    """OpenAlex academic trends - FREE API"""
    
    def __init__(self):
        super().__init__("openalex")
        self.base_url = "https://api.openalex.org"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch academic research trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search for works
                    url = f"{self.base_url}/works?search={term}&filter=publication_year:2023-2024&per_page=25"
                    
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            
                            works = data.get('results', [])
                            if works:
                                # Calculate momentum based on citation velocity
                                total_citations = sum(w.get('cited_by_count', 0) for w in works)
                                avg_citations = total_citations / len(works)
                                
                                momentum = min(avg_citations / 10, 1.0)
                                
                                # Extract concepts
                                concepts = []
                                for work in works:
                                    for concept in work.get('concepts', []):
                                        if concept.get('score', 0) > 0.5:
                                            concepts.append(concept['display_name'])
                                
                                signals.append(TrendSignal(
                                    term=term,
                                    source=self.name,
                                    strength=momentum,
                                    timestamp=datetime.now(),
                                    metadata={
                                        'work_count': len(works),
                                        'avg_citations': avg_citations,
                                        'top_concepts': list(set(concepts))[:10],
                                        'recent_titles': [w.get('title', '') for w in works[:3]]
                                    }
                                ))
                                
                except Exception as e:
                    logger.debug(f"Error fetching OpenAlex data for {term}: {e}")
        
        return signals


class CrossrefTrendSource(TrendSource):
    """Crossref research trends - FREE API"""
    
    def __init__(self):
        super().__init__("crossref")
        self.base_url = "https://api.crossref.org"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch research publication trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search recent works
                    url = f"{self.base_url}/works?query={term}&filter=from-pub-date:2023&rows=20"
                    
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            
                            items = data.get('message', {}).get('items', [])
                            if items:
                                # Calculate momentum based on publication frequency
                                momentum = min(len(items) / 20, 1.0)
                                
                                # Extract subjects
                                subjects = []
                                for item in items:
                                    subjects.extend(item.get('subject', []))
                                
                                signals.append(TrendSignal(
                                    term=term,
                                    source=self.name,
                                    strength=momentum,
                                    timestamp=datetime.now(),
                                    metadata={
                                        'publication_count': len(items),
                                        'subjects': list(set(subjects))[:10],
                                        'publishers': list(set(item.get('publisher', '') for item in items))[:5]
                                    }
                                ))
                                
                except Exception as e:
                    logger.debug(f"Error fetching Crossref data for {term}: {e}")
        
        return signals


class MastodonTrendSource(TrendSource):
    """Mastodon federated social trends - FREE API"""
    
    def __init__(self):
        super().__init__("mastodon")
        # Using mastodon.social as default instance
        self.base_url = "https://mastodon.social/api/v1"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch Mastodon trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            try:
                # Get trending tags
                url = f"{self.base_url}/trends/tags"
                async with session.get(url) as resp:
                    if resp.status == 200:
                        tags = await resp.json()
                        
                        for term in terms:
                            # Check if term matches any trending tag
                            for tag in tags:
                                if term.lower() in tag['name'].lower():
                                    # Calculate momentum based on usage
                                    uses = int(tag.get('history', [{}])[0].get('uses', 0))
                                    momentum = min(uses / 1000, 1.0)
                                    
                                    signals.append(TrendSignal(
                                        term=term,
                                        source=self.name,
                                        strength=momentum,
                                        timestamp=datetime.now(),
                                        metadata={
                                            'tag': tag['name'],
                                            'url': tag['url'],
                                            'uses_today': uses,
                                            'accounts_today': tag.get('history', [{}])[0].get('accounts', 0)
                                        }
                                    ))
                                    
            except Exception as e:
                logger.debug(f"Error fetching Mastodon data: {e}")
        
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending Mastodon tags"""
        discovered = set()
        
        async with aiohttp.ClientSession() as session:
            try:
                # Get trending tags
                url = f"{self.base_url}/trends/tags?limit=40"
                async with session.get(url) as resp:
                    if resp.status == 200:
                        tags = await resp.json()
                        
                        for tag in tags:
                            name = tag['name'].lower()
                            discovered.add(name)
                            
                            # Extract compound words
                            if '-' in name:
                                discovered.update(name.split('-'))
                                
            except Exception as e:
                logger.error(f"Error discovering Mastodon trends: {e}")
        
        return list(discovered)[:limit]


class KaggleTrendSource(TrendSource):
    """Kaggle data science trends - FREE API"""
    
    def __init__(self):
        super().__init__("kaggle")
        # Note: Full API requires auth, using public endpoints
        self.base_url = "https://www.kaggle.com/api/v1"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch Kaggle competition and dataset trends"""
        signals = []
        
        # For now, return placeholder data
        # In production, would scrape public Kaggle pages
        for term in terms:
            if any(keyword in term.lower() for keyword in ['ml', 'ai', 'data', 'model']):
                signals.append(TrendSignal(
                    term=term,
                    source=self.name,
                    strength=0.6,
                    timestamp=datetime.now(),
                    metadata={
                        'type': 'data_science',
                        'relevance': 'high'
                    }
                ))
        
        return signals