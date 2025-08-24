"""Utilities for networking, caching, and performance optimization"""

import asyncio
import hashlib
import json
import ssl
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import wraps
from typing import Any, Callable, Dict, List, Optional, TypeVar, Union

import aiohttp
import httpx
import redis
import requests
from loguru import logger
from ratelimit import limits, sleep_and_retry
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import settings

T = TypeVar("T")

# Initialize Redis client for caching
try:
    redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    redis_client.ping()
    logger.info("Redis connection established")
except Exception as e:
    logger.warning(f"Redis connection failed: {e}. Using in-memory cache.")
    redis_client = None

# In-memory cache fallback
memory_cache: Dict[str, Dict[str, Any]] = {}


class RateLimiter:
    """Advanced rate limiting with multiple strategies"""
    
    def __init__(self, calls_per_second: int = 10):
        self.calls_per_second = calls_per_second
        self.last_call = 0
        self.call_times: List[float] = []
    
    def wait_if_needed(self):
        """Wait if rate limit would be exceeded"""
        now = time.time()
        # Remove calls older than 1 second
        self.call_times = [t for t in self.call_times if now - t < 1]
        
        if len(self.call_times) >= self.calls_per_second:
            sleep_time = 1 - (now - self.call_times[0])
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        self.call_times.append(time.time())


class NetworkClient:
    """Advanced network client with retry, caching, and rate limiting"""
    
    def __init__(self, 
                 proxies: Optional[Dict[str, str]] = None,
                 rate_limit: int = 50,
                 timeout: int = 10,
                 max_retries: int = 3):
        self.proxies = proxies or settings.proxies
        self.rate_limiter = RateLimiter(rate_limit)
        self.timeout = timeout
        self.max_retries = max_retries
        
        # Session for connection pooling
        self.session = requests.Session()
        if self.proxies:
            self.session.proxies.update(self.proxies)
        
        # Default headers
        self.session.headers.update({
            "User-Agent": "DomainRadar/2.0 (https://domainradar.ai)",
            "Accept": "application/json, text/html, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1",
        })
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    def get(self, url: str, **kwargs) -> requests.Response:
        """GET request with retry and rate limiting"""
        self.rate_limiter.wait_if_needed()
        kwargs.setdefault("timeout", self.timeout)
        
        try:
            response = self.session.get(url, **kwargs)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            logger.warning(f"GET {url} failed: {e}")
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    def post(self, url: str, **kwargs) -> requests.Response:
        """POST request with retry and rate limiting"""
        self.rate_limiter.wait_if_needed()
        kwargs.setdefault("timeout", self.timeout)
        
        try:
            response = self.session.post(url, **kwargs)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            logger.warning(f"POST {url} failed: {e}")
            raise
    
    def head(self, url: str, **kwargs) -> Optional[requests.Response]:
        """HEAD request for checking existence"""
        self.rate_limiter.wait_if_needed()
        kwargs.setdefault("timeout", 5)
        kwargs.setdefault("allow_redirects", True)
        
        try:
            response = self.session.head(url, **kwargs)
            return response
        except Exception as e:
            logger.debug(f"HEAD {url} failed: {e}")
            return None
    
    def close(self):
        """Close the session"""
        self.session.close()


class AsyncNetworkClient:
    """Asynchronous network client for high-performance operations"""
    
    def __init__(self, 
                 proxies: Optional[Dict[str, str]] = None,
                 rate_limit: int = 100,
                 timeout: int = 10):
        self.proxies = proxies or settings.proxies
        self.rate_limit = rate_limit
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.semaphore = asyncio.Semaphore(rate_limit)
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        # Create SSL context that ignores certificate verification for problematic sites
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        connector = aiohttp.TCPConnector(ssl=ssl_context)
        self.session = aiohttp.ClientSession(
            timeout=self.timeout,
            connector=connector,
            headers={
                "User-Agent": "DomainRadar/2.0 (https://domainradar.ai)",
            }
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get(self, url: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Async GET request returning JSON"""
        async with self.semaphore:
            try:
                async with self.session.get(url, proxy=self.proxies.get("http") if self.proxies else None, **kwargs) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        logger.warning(f"GET {url} returned {response.status}")
                        return None
            except Exception as e:
                logger.warning(f"Async GET {url} failed: {e}")
                return None
    
    async def get_text(self, url: str, **kwargs) -> Optional[str]:
        """Async GET request returning text"""
        async with self.semaphore:
            try:
                async with self.session.get(url, proxy=self.proxies.get("http") if self.proxies else None, **kwargs) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        logger.warning(f"GET {url} returned {response.status}")
                        return None
            except Exception as e:
                logger.warning(f"Async GET {url} failed: {e}")
                return None
    
    async def head(self, url: str, **kwargs) -> Optional[int]:
        """Async HEAD request, returns status code"""
        async with self.semaphore:
            try:
                async with self.session.head(url, proxy=self.proxies.get("http") if self.proxies else None, **kwargs) as response:
                    return response.status
            except Exception as e:
                logger.debug(f"Async HEAD {url} failed: {e}")
                return None
    
    async def post(self, url: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Async POST request"""
        async with self.semaphore:
            try:
                async with self.session.post(url, proxy=self.proxies.get("http") if self.proxies else None, **kwargs) as response:
                    if response.status in (200, 201):
                        return await response.json()
                    else:
                        logger.warning(f"POST {url} returned {response.status}")
                        return None
            except Exception as e:
                logger.warning(f"Async POST {url} failed: {e}")
                return None


def cache_key(prefix: str, *args, **kwargs) -> str:
    """Generate a cache key from arguments"""
    key_data = {
        "prefix": prefix,
        "args": args,
        "kwargs": kwargs
    }
    key_str = json.dumps(key_data, sort_keys=True)
    return f"{prefix}:{hashlib.md5(key_str.encode()).hexdigest()}"


def cached(prefix: str, ttl: int = 3600):
    """Decorator for caching function results"""
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            # Generate cache key
            key = cache_key(prefix, *args, **kwargs)
            
            # Try Redis first
            if redis_client:
                try:
                    cached_value = redis_client.get(key)
                    if cached_value:
                        logger.debug(f"Cache hit: {key}")
                        return json.loads(cached_value)
                except Exception as e:
                    logger.warning(f"Redis get error: {e}")
            
            # Try memory cache
            if key in memory_cache:
                entry = memory_cache[key]
                if time.time() - entry["timestamp"] < ttl:
                    logger.debug(f"Memory cache hit: {key}")
                    return entry["value"]
            
            # Cache miss - call function
            logger.debug(f"Cache miss: {key}")
            result = func(*args, **kwargs)
            
            # Store in cache
            if redis_client:
                try:
                    redis_client.setex(key, ttl, json.dumps(result))
                except Exception as e:
                    logger.warning(f"Redis set error: {e}")
            
            # Store in memory cache
            memory_cache[key] = {
                "value": result,
                "timestamp": time.time()
            }
            
            return result
        
        return wrapper
    return decorator


def batch_process(items: List[T], 
                  func: Callable[[T], Any], 
                  batch_size: int = 100,
                  max_workers: int = 10) -> List[Any]:
    """Process items in batches with parallel execution"""
    results = []
    
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        batch_results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_item = {executor.submit(func, item): item for item in batch}
            
            for future in as_completed(future_to_item):
                try:
                    result = future.result()
                    batch_results.append(result)
                except Exception as e:
                    item = future_to_item[future]
                    logger.error(f"Error processing {item}: {e}")
                    batch_results.append(None)
        
        results.extend(batch_results)
        logger.info(f"Processed batch {i//batch_size + 1}/{(len(items) + batch_size - 1)//batch_size}")
    
    return results


async def async_batch_process(items: List[T],
                              func: Callable[[T], Any],
                              batch_size: int = 100,
                              max_concurrent: int = 50) -> List[Any]:
    """Async batch processing for maximum performance"""
    results = []
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def process_with_semaphore(item):
        async with semaphore:
            return await func(item)
    
    for i in range(0, len(items), batch_size):
        batch = items[i:i + batch_size]
        batch_tasks = [process_with_semaphore(item) for item in batch]
        batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
        
        # Handle exceptions
        for idx, result in enumerate(batch_results):
            if isinstance(result, Exception):
                logger.error(f"Error processing {batch[idx]}: {result}")
                batch_results[idx] = None
        
        results.extend(batch_results)
        logger.info(f"Async processed batch {i//batch_size + 1}/{(len(items) + batch_size - 1)//batch_size}")
    
    return results


def sanitize_domain_name(name: str) -> str:
    """Sanitize a string to be a valid domain name"""
    # Convert to lowercase
    name = name.lower()
    
    # Remove non-alphanumeric characters except hyphens
    name = "".join(c for c in name if c.isalnum() or c == "-")
    
    # Remove leading/trailing hyphens
    name = name.strip("-")
    
    # Ensure it doesn't start with a number
    if name and name[0].isdigit():
        name = "a" + name
    
    # Limit length
    name = name[:63]
    
    return name


def is_valid_domain(domain: str) -> bool:
    """Check if a domain name is valid"""
    import re
    
    # Basic domain validation regex
    pattern = r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?$'
    
    if not re.match(pattern, domain):
        return False
    
    # Check length
    if len(domain) > 253:
        return False
    
    # Check label length
    labels = domain.split(".")
    for label in labels:
        if len(label) > 63 or len(label) == 0:
            return False
    
    return True


def get_domain_parts(domain: str) -> Dict[str, str]:
    """Extract parts of a domain name"""
    import tldextract
    
    extracted = tldextract.extract(domain)
    return {
        "subdomain": extracted.subdomain,
        "domain": extracted.domain,
        "suffix": extracted.suffix,
        "registered_domain": extracted.registered_domain,
        "fqdn": extracted.fqdn
    }


class PerformanceTimer:
    """Context manager for timing operations"""
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.time()
        duration = self.end_time - self.start_time
        logger.info(f"{self.operation_name} took {duration:.2f} seconds")
    
    @property
    def elapsed(self) -> float:
        if self.start_time is None:
            return 0
        if self.end_time is None:
            return time.time() - self.start_time
        return self.end_time - self.start_time


# Export commonly used utilities
__all__ = [
    "NetworkClient",
    "AsyncNetworkClient", 
    "RateLimiter",
    "cached",
    "cache_key",
    "batch_process",
    "async_batch_process",
    "sanitize_domain_name",
    "is_valid_domain",
    "get_domain_parts",
    "PerformanceTimer",
    "redis_client",
    "memory_cache"
]