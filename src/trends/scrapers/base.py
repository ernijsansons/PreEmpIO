"""Base scraper with rate limiting and caching"""

import asyncio
import hashlib
import json
import ssl
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

import aiohttp
from loguru import logger
from fake_useragent import UserAgent


class BaseScraper(ABC):
    """Base class for all web scrapers"""
    
    def __init__(self, 
                 cache_dir: Optional[Path] = None,
                 cache_ttl: int = 3600,
                 rate_limit: float = 1.0):
        self.cache_dir = cache_dir or Path("data/cache/scrapers")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_ttl = cache_ttl  # seconds
        self.rate_limit = rate_limit  # seconds between requests
        self.last_request = 0
        self.ua = UserAgent()
        
        # Session with rotating user agents
        self.session = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            headers={"User-Agent": self.ua.random}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    @abstractmethod
    async def scrape(self) -> List[Dict[str, Any]]:
        """Scrape data from source"""
        pass
    
    async def fetch(self, url: str, **kwargs) -> str:
        """Fetch URL with rate limiting and caching"""
        # Check cache first
        cached = self._get_cache(url)
        if cached:
            logger.debug(f"Cache hit for {url}")
            return cached
        
        # Initialize session if not exists
        if self.session is None:
            # Create SSL context that ignores certificate verification for problematic sites
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
            connector = aiohttp.TCPConnector(ssl=ssl_context)
            self.session = aiohttp.ClientSession(
                connector=connector,
                headers={"User-Agent": self.ua.random}
            )
        
        # Rate limiting
        await self._rate_limit()
        
        # Rotate user agent
        if self.session:
            self.session.headers.update({"User-Agent": self.ua.random})
        
        try:
            async with self.session.get(url, **kwargs) as response:
                response.raise_for_status()
                content = await response.text()
                
                # Cache the result
                self._set_cache(url, content)
                
                return content
                
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            raise
    
    async def close(self):
        """Close the session"""
        if self.session and not self.session.closed:
            await self.session.close()
            self.session = None
    
    async def _rate_limit(self):
        """Enforce rate limiting"""
        elapsed = time.time() - self.last_request
        if elapsed < self.rate_limit:
            await asyncio.sleep(self.rate_limit - elapsed)
        self.last_request = time.time()
    
    def _get_cache_key(self, url: str) -> str:
        """Generate cache key from URL"""
        return hashlib.md5(url.encode()).hexdigest()
    
    def _get_cache(self, url: str) -> Optional[str]:
        """Get cached content"""
        cache_key = self._get_cache_key(url)
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        if not cache_file.exists():
            return None
        
        try:
            with open(cache_file, 'r') as f:
                data = json.load(f)
            
            # Check if cache is still valid
            cached_at = datetime.fromisoformat(data['cached_at'])
            if datetime.now() - cached_at > timedelta(seconds=self.cache_ttl):
                cache_file.unlink()  # Delete expired cache
                return None
            
            return data['content']
            
        except Exception as e:
            logger.error(f"Error reading cache: {e}")
            return None
    
    def _set_cache(self, url: str, content: str):
        """Cache content"""
        cache_key = self._get_cache_key(url)
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        try:
            with open(cache_file, 'w') as f:
                json.dump({
                    'url': url,
                    'content': content,
                    'cached_at': datetime.now().isoformat()
                }, f)
        except Exception as e:
            logger.error(f"Error writing cache: {e}")
    
    def extract_keywords(self, text: str, min_length: int = 3) -> List[str]:
        """Extract potential domain keywords from text"""
        import re
        
        # Extract words
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        # Filter and clean
        keywords = []
        seen = set()
        
        for word in words:
            if (len(word) >= min_length and 
                word not in seen and
                not self._is_common_word(word)):
                keywords.append(word)
                seen.add(word)
        
        return keywords
    
    def _is_common_word(self, word: str) -> bool:
        """Check if word is too common for domain names"""
        common = {
            'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all',
            'can', 'had', 'her', 'was', 'one', 'our', 'out', 'day',
            'get', 'has', 'him', 'his', 'how', 'its', 'may', 'new',
            'now', 'old', 'see', 'two', 'way', 'who', 'boy', 'did',
            'its', 'let', 'put', 'say', 'she', 'too', 'use'
        }
        return word in common