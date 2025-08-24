"""Package registry trend sources - all FREE APIs"""

import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import Dict, List
from loguru import logger

from ..base import TrendSource, TrendSignal


class NpmTrendSource(TrendSource):
    """npm registry trends - FREE API"""
    
    def __init__(self):
        super().__init__("npm")
        self.base_url = "https://registry.npmjs.org"
        self.downloads_url = "https://api.npmjs.org/downloads/point/last-week"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch npm package trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search for packages
                    search_url = f"https://registry.npmjs.org/-/v1/search?text={term}&size=20"
                    
                    async with session.get(search_url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            
                            for pkg in data.get('objects', [])[:10]:
                                package_name = pkg['package']['name']
                                
                                # Get download stats
                                downloads = await self._get_downloads(session, package_name)
                                
                                # Calculate momentum based on downloads
                                if downloads > 10000:
                                    momentum = min(downloads / 1000000, 1.0)  # Cap at 1M
                                else:
                                    momentum = downloads / 50000
                                
                                signals.append(TrendSignal(
                                    term=term,
                                    source=self.name,
                                    strength=momentum,
                                    timestamp=datetime.now(),
                                    metadata={
                                        'package': package_name,
                                        'downloads_weekly': downloads,
                                        'description': pkg['package'].get('description', ''),
                                        'keywords': pkg['package'].get('keywords', [])
                                    }
                                ))
                                
                except Exception as e:
                    logger.error(f"Error fetching npm data for {term}: {e}")
        
        return signals
    
    async def _get_downloads(self, session: aiohttp.ClientSession, package_name: str) -> int:
        """Get download count for package"""
        try:
            url = f"{self.downloads_url}/{package_name}"
            async with session.get(url) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get('downloads', 0)
        except:
            return 0
        return 0
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending packages"""
        discovered = set()
        
        async with aiohttp.ClientSession() as session:
            # Get new packages
            try:
                url = "https://registry.npmjs.org/-/v1/search?text=keywords:trending&size=50"
                async with session.get(url) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        
                        for pkg in data.get('objects', []):
                            name = pkg['package']['name']
                            keywords = pkg['package'].get('keywords', [])
                            
                            # Extract potential domain names
                            discovered.add(name.replace('@', '').replace('/', '-'))
                            discovered.update(kw for kw in keywords if len(kw) > 3)
                            
            except Exception as e:
                logger.error(f"Error discovering npm trends: {e}")
        
        return list(discovered)[:limit]


class PyPITrendSource(TrendSource):
    """PyPI (Python Package Index) trends - FREE API"""
    
    def __init__(self):
        super().__init__("pypi")
        self.base_url = "https://pypi.org/pypi"
        self.stats_url = "https://pypistats.org/api"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch PyPI package trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search PyPI
                    search_url = f"https://pypi.org/search/?q={term}"
                    
                    # Get package info
                    pkg_url = f"{self.base_url}/{term}/json"
                    async with session.get(pkg_url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            
                            # Get package metadata
                            info = data.get('info', {})
                            
                            # Try to get download stats
                            downloads = await self._get_download_stats(session, term)
                            
                            # Calculate momentum
                            momentum = min(downloads / 100000, 1.0) if downloads else 0.1
                            
                            signals.append(TrendSignal(
                                term=term,
                                source=self.name,
                                strength=momentum,
                                timestamp=datetime.now(),
                                metadata={
                                    'package': info.get('name', term),
                                    'version': info.get('version', ''),
                                    'summary': info.get('summary', ''),
                                    'keywords': info.get('keywords', '').split(),
                                    'downloads_estimate': downloads
                                }
                            ))
                            
                except Exception as e:
                    logger.debug(f"Error fetching PyPI data for {term}: {e}")
        
        return signals
    
    async def _get_download_stats(self, session: aiohttp.ClientSession, package: str) -> int:
        """Get download statistics"""
        # PyPI stats are limited without API key, so use estimates
        try:
            # Alternative: check package popularity
            url = f"{self.base_url}/{package}/json"
            async with session.get(url) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    # Estimate based on release history
                    releases = len(data.get('releases', {}))
                    return releases * 1000  # Rough estimate
        except:
            pass
        return 0
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending Python packages"""
        discovered = set()
        
        # Common Python package prefixes/suffixes
        patterns = [
            'py', 'python', 'django', 'flask', 'fastapi',
            'ml', 'ai', 'data', 'web', 'api', 'cli'
        ]
        
        async with aiohttp.ClientSession() as session:
            for pattern in patterns:
                for seed in seed_terms:
                    try:
                        # Try combinations
                        candidates = [
                            f"{pattern}-{seed}",
                            f"{seed}-{pattern}",
                            f"py{seed}",
                            f"{seed}py"
                        ]
                        
                        for candidate in candidates:
                            url = f"{self.base_url}/{candidate}/json"
                            async with session.get(url) as resp:
                                if resp.status == 200:
                                    discovered.add(candidate)
                                    
                    except:
                        pass
        
        return list(discovered)[:limit]


class RubyGemsTrendSource(TrendSource):
    """RubyGems trends - FREE API"""
    
    def __init__(self):
        super().__init__("rubygems")
        self.base_url = "https://rubygems.org/api/v1"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch RubyGems trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search for gems
                    search_url = f"{self.base_url}/search.json?query={term}"
                    
                    async with session.get(search_url) as resp:
                        if resp.status == 200:
                            gems = await resp.json()
                            
                            for gem in gems[:5]:
                                # Get gem details
                                gem_url = f"{self.base_url}/gems/{gem['name']}.json"
                                
                                async with session.get(gem_url) as detail_resp:
                                    if detail_resp.status == 200:
                                        details = await detail_resp.json()
                                        
                                        downloads = details.get('downloads', 0)
                                        momentum = min(downloads / 500000, 1.0)
                                        
                                        signals.append(TrendSignal(
                                            term=term,
                                            source=self.name,
                                            strength=momentum,
                                            timestamp=datetime.now(),
                                            metadata={
                                                'gem': gem['name'],
                                                'downloads': downloads,
                                                'version': details.get('version', ''),
                                                'info': details.get('info', '')
                                            }
                                        ))
                                        
                except Exception as e:
                    logger.debug(f"Error fetching RubyGems data for {term}: {e}")
        
        return signals


class CratesIOTrendSource(TrendSource):
    """crates.io (Rust) trends - FREE API"""
    
    def __init__(self):
        super().__init__("crates.io")
        self.base_url = "https://crates.io/api/v1"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch Rust crate trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search crates
                    search_url = f"{self.base_url}/crates?q={term}&per_page=10"
                    
                    async with session.get(search_url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            
                            for crate in data.get('crates', []):
                                downloads = crate.get('downloads', 0)
                                recent_downloads = crate.get('recent_downloads', 0)
                                
                                # Calculate momentum based on recent activity
                                momentum = min(recent_downloads / 50000, 1.0)
                                
                                signals.append(TrendSignal(
                                    term=term,
                                    source=self.name,
                                    strength=momentum,
                                    timestamp=datetime.now(),
                                    metadata={
                                        'crate': crate['name'],
                                        'downloads': downloads,
                                        'recent_downloads': recent_downloads,
                                        'description': crate.get('description', ''),
                                        'keywords': crate.get('keywords', [])
                                    }
                                ))
                                
                except Exception as e:
                    logger.debug(f"Error fetching crates.io data for {term}: {e}")
        
        return signals


class PackagistTrendSource(TrendSource):
    """Packagist (PHP) trends - FREE API"""
    
    def __init__(self):
        super().__init__("packagist")
        self.base_url = "https://packagist.org"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch PHP package trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search packages
                    search_url = f"{self.base_url}/search.json?q={term}"
                    
                    async with session.get(search_url) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            
                            for pkg in data.get('results', [])[:5]:
                                downloads = pkg.get('downloads', 0)
                                momentum = min(downloads / 100000, 1.0)
                                
                                signals.append(TrendSignal(
                                    term=term,
                                    source=self.name,
                                    strength=momentum,
                                    timestamp=datetime.now(),
                                    metadata={
                                        'package': pkg['name'],
                                        'downloads': downloads,
                                        'description': pkg.get('description', ''),
                                        'repository': pkg.get('repository', '')
                                    }
                                ))
                                
                except Exception as e:
                    logger.debug(f"Error fetching Packagist data for {term}: {e}")
        
        return signals


class DevToTrendSource(TrendSource):
    """DEV.to community trends - FREE API"""
    
    def __init__(self):
        super().__init__("dev.to")
        self.base_url = "https://dev.to/api"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch DEV.to article trends"""
        signals = []
        
        async with aiohttp.ClientSession() as session:
            for term in terms:
                try:
                    # Search articles
                    search_url = f"{self.base_url}/articles?tag={term}&per_page=30"
                    
                    async with session.get(search_url) as resp:
                        if resp.status == 200:
                            articles = await resp.json()
                            
                            if articles:
                                # Calculate momentum based on engagement
                                total_reactions = sum(a.get('positive_reactions_count', 0) for a in articles)
                                total_comments = sum(a.get('comments_count', 0) for a in articles)
                                
                                engagement = total_reactions + (total_comments * 2)
                                momentum = min(engagement / 1000, 1.0)
                                
                                # Extract trending tags
                                all_tags = []
                                for article in articles:
                                    all_tags.extend(article.get('tag_list', []))
                                
                                signals.append(TrendSignal(
                                    term=term,
                                    source=self.name,
                                    strength=momentum,
                                    timestamp=datetime.now(),
                                    metadata={
                                        'article_count': len(articles),
                                        'total_reactions': total_reactions,
                                        'total_comments': total_comments,
                                        'related_tags': list(set(all_tags))[:10]
                                    }
                                ))
                                
                except Exception as e:
                    logger.debug(f"Error fetching DEV.to data for {term}: {e}")
        
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending topics on DEV.to"""
        discovered = set()
        
        async with aiohttp.ClientSession() as session:
            try:
                # Get trending articles
                url = f"{self.base_url}/articles?state=rising&per_page=100"
                
                async with session.get(url) as resp:
                    if resp.status == 200:
                        articles = await resp.json()
                        
                        for article in articles:
                            # Extract tags
                            tags = article.get('tag_list', [])
                            discovered.update(tag for tag in tags if len(tag) > 3)
                            
                            # Extract keywords from title
                            title_words = article.get('title', '').lower().split()
                            discovered.update(w for w in title_words if len(w) > 4 and w.isalpha())
                            
            except Exception as e:
                logger.error(f"Error discovering DEV.to trends: {e}")
        
        return list(discovered)[:limit]