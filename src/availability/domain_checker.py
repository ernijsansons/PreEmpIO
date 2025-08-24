"""Domain availability checking with multiple registrar support"""

import asyncio
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import quote

import aiohttp
import dns.resolver
from loguru import logger

from ..config import settings
from ..utils import AsyncNetworkClient, cached, PerformanceTimer, is_valid_domain
from ..utils.retry import retry_domain_check, retry_with_backoff


@dataclass
class DomainCheckResult:
    """Result of domain availability check"""
    domain: str
    tld: str
    available: bool
    registrar: str
    price: Optional[float] = None
    premium: bool = False
    error: Optional[str] = None
    checked_at: datetime = None
    
    def __post_init__(self):
        if self.checked_at is None:
            self.checked_at = datetime.utcnow()


class RegistrarAdapter:
    """Base class for registrar adapters"""
    
    def __init__(self, name: str):
        self.name = name
        self.rate_limit = 10  # requests per second
        self.last_request = 0
    
    async def check_availability(self, domain: str) -> DomainCheckResult:
        """Check domain availability"""
        raise NotImplementedError
    
    async def check_bulk(self, domains: List[str]) -> List[DomainCheckResult]:
        """Check multiple domains"""
        results = []
        for domain in domains:
            result = await self.check_availability(domain)
            results.append(result)
            await self._rate_limit()
        return results
    
    async def _rate_limit(self):
        """Enforce rate limiting"""
        elapsed = time.time() - self.last_request
        if elapsed < 1.0 / self.rate_limit:
            await asyncio.sleep(1.0 / self.rate_limit - elapsed)
        self.last_request = time.time()


class NamecheapAdapter(RegistrarAdapter):
    """Namecheap API adapter"""
    
    def __init__(self):
        super().__init__("Namecheap")
        self.api_user = settings.namecheap_api_user
        self.api_key = settings.namecheap_api_key
        self.client_ip = settings.namecheap_client_ip
        self.base_url = "https://api.namecheap.com/xml.response"
        self.enabled = bool(self.api_user and self.api_key)
    
    @retry_domain_check
    async def check_availability(self, domain: str) -> DomainCheckResult:
        """Check domain availability via Namecheap API"""
        if not self.enabled:
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name,
                error="Namecheap API not configured"
            )
        
        try:
            # Extract domain and TLD
            parts = domain.split(".", 1)
            if len(parts) != 2:
                return DomainCheckResult(
                    domain=domain,
                    tld="",
                    available=False,
                    registrar=self.name,
                    error="Invalid domain format"
                )
            
            sld, tld = parts
            
            # API parameters
            params = {
                "ApiUser": self.api_user,
                "ApiKey": self.api_key,
                "UserName": self.api_user,
                "ClientIp": self.client_ip,
                "Command": "namecheap.domains.check",
                "DomainList": domain
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        text = await response.text()
                        
                        # Parse XML response (simplified)
                        available = 'Available="true"' in text
                        premium = 'IsPremiumName="true"' in text
                        
                        # Extract price if available
                        price = None
                        if 'Price="' in text:
                            try:
                                price_start = text.find('Price="') + 7
                                price_end = text.find('"', price_start)
                                price = float(text[price_start:price_end])
                            except:
                                pass
                        
                        return DomainCheckResult(
                            domain=domain,
                            tld=tld,
                            available=available,
                            registrar=self.name,
                            price=price,
                            premium=premium
                        )
                    else:
                        return DomainCheckResult(
                            domain=domain,
                            tld=tld,
                            available=False,
                            registrar=self.name,
                            error=f"API error: {response.status}"
                        )
        
        except Exception as e:
            logger.error(f"Namecheap check error for {domain}: {e}")
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name,
                error=str(e)
            )
    
    def _extract_tld(self, domain: str) -> str:
        """Extract TLD from domain"""
        parts = domain.split(".", 1)
        return f".{parts[1]}" if len(parts) > 1 else ""


class GoDaddyAdapter(RegistrarAdapter):
    """GoDaddy API adapter"""
    
    def __init__(self):
        super().__init__("GoDaddy")
        self.api_key = settings.godaddy_api_key
        self.api_secret = settings.godaddy_api_secret
        self.base_url = "https://api.godaddy.com/v1"
        self.enabled = bool(self.api_key and self.api_secret)
    
    @retry_domain_check
    async def check_availability(self, domain: str) -> DomainCheckResult:
        """Check domain availability via GoDaddy API"""
        if not self.enabled:
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name,
                error="GoDaddy API not configured"
            )
        
        try:
            headers = {
                "Authorization": f"sso-key {self.api_key}:{self.api_secret}",
                "Accept": "application/json"
            }
            
            url = f"{self.base_url}/domains/available"
            params = {"domain": domain}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        return DomainCheckResult(
                            domain=domain,
                            tld=self._extract_tld(domain),
                            available=data.get("available", False),
                            registrar=self.name,
                            price=data.get("price", {}).get("current"),
                            premium=data.get("definitive", False) and data.get("price", {}).get("premium", False)
                        )
                    else:
                        return DomainCheckResult(
                            domain=domain,
                            tld=self._extract_tld(domain),
                            available=False,
                            registrar=self.name,
                            error=f"API error: {response.status}"
                        )
        
        except Exception as e:
            logger.error(f"GoDaddy check error for {domain}: {e}")
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name,
                error=str(e)
            )
    
    def _extract_tld(self, domain: str) -> str:
        """Extract TLD from domain"""
        parts = domain.split(".", 1)
        return f".{parts[1]}" if len(parts) > 1 else ""


class DynadotAdapter(RegistrarAdapter):
    """Dynadot API adapter"""
    
    def __init__(self):
        super().__init__("Dynadot")
        self.api_key = settings.dynadot_api_key
        self.base_url = "https://api.dynadot.com/api3.json"
        self.enabled = bool(self.api_key)
    
    async def check_availability(self, domain: str) -> DomainCheckResult:
        """Check domain availability via Dynadot API"""
        if not self.enabled:
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name,
                error="Dynadot API not configured"
            )
        
        try:
            params = {
                "key": self.api_key,
                "command": "search",
                "domain0": domain
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        if data.get("SearchResponse", {}).get("ResponseCode") == "0":
                            search_results = data.get("SearchResponse", {}).get("SearchResults", [])
                            if search_results:
                                result = search_results[0]
                                return DomainCheckResult(
                                    domain=domain,
                                    tld=self._extract_tld(domain),
                                    available=result.get("Available", "no") == "yes",
                                    registrar=self.name,
                                    price=float(result.get("Price", 0)) / 100 if result.get("Price") else None
                                )
                        
                        return DomainCheckResult(
                            domain=domain,
                            tld=self._extract_tld(domain),
                            available=False,
                            registrar=self.name,
                            error="Invalid API response"
                        )
                    else:
                        return DomainCheckResult(
                            domain=domain,
                            tld=self._extract_tld(domain),
                            available=False,
                            registrar=self.name,
                            error=f"API error: {response.status}"
                        )
        
        except Exception as e:
            logger.error(f"Dynadot check error for {domain}: {e}")
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name,
                error=str(e)
            )
    
    def _extract_tld(self, domain: str) -> str:
        """Extract TLD from domain"""
        parts = domain.split(".", 1)
        return f".{parts[1]}" if len(parts) > 1 else ""


class WHOISChecker(RegistrarAdapter):
    """WHOIS-based domain checker (fallback)"""
    
    def __init__(self):
        super().__init__("WHOIS")
        self.rate_limit = 2  # Be respectful of WHOIS servers
    
    async def check_availability(self, domain: str) -> DomainCheckResult:
        """Check domain availability using WHOIS"""
        try:
            import python_whois
            
            # Perform WHOIS lookup
            whois_data = python_whois.whois(domain)
            
            # If domain has creation date, it's registered
            available = not bool(whois_data.get("creation_date"))
            
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=available,
                registrar=self.name
            )
        
        except Exception as e:
            # If WHOIS fails, try DNS
            return await self._check_via_dns(domain)
    
    async def _check_via_dns(self, domain: str) -> DomainCheckResult:
        """Fallback to DNS checking"""
        try:
            # Try to resolve the domain
            resolver = dns.resolver.Resolver()
            resolver.timeout = 2
            resolver.lifetime = 2
            
            # Try to resolve A record
            answers = resolver.resolve(domain, 'A')
            
            # If we get answers, domain is registered
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name
            )
        
        except dns.resolver.NXDOMAIN:
            # Domain doesn't exist, might be available
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=True,
                registrar=self.name
            )
        
        except Exception as e:
            return DomainCheckResult(
                domain=domain,
                tld=self._extract_tld(domain),
                available=False,
                registrar=self.name,
                error=f"DNS check failed: {str(e)}"
            )
    
    def _extract_tld(self, domain: str) -> str:
        """Extract TLD from domain"""
        parts = domain.split(".", 1)
        return f".{parts[1]}" if len(parts) > 1 else ""


class DomainAvailabilityChecker:
    """Main domain availability checker with multi-registrar support"""
    
    def __init__(self):
        self.adapters = self._initialize_adapters()
        self.cache = {}
        self.cache_ttl = 3600  # 1 hour
    
    def _initialize_adapters(self) -> List[RegistrarAdapter]:
        """Initialize all available adapters"""
        adapters = []
        
        # Add configured registrars
        if settings.namecheap_api_key:
            adapters.append(NamecheapAdapter())
        
        if settings.godaddy_api_key:
            adapters.append(GoDaddyAdapter())
        
        if settings.dynadot_api_key:
            adapters.append(DynadotAdapter())
        
        # Always add WHOIS as fallback
        adapters.append(WHOISChecker())
        
        logger.info(f"Initialized {len(adapters)} domain checking adapters")
        return adapters
    
    async def check_domain(self, domain: str, use_cache: bool = True) -> DomainCheckResult:
        """Check single domain availability"""
        if not is_valid_domain(domain):
            return DomainCheckResult(
                domain=domain,
                tld="",
                available=False,
                registrar="System",
                error="Invalid domain format"
            )
        
        # Check cache
        if use_cache and domain in self.cache:
            cached_result, cached_time = self.cache[domain]
            if datetime.utcnow() - cached_time < timedelta(seconds=self.cache_ttl):
                return cached_result
        
        # Try each adapter until we get a definitive result
        for adapter in self.adapters:
            try:
                result = await adapter.check_availability(domain)
                
                if not result.error:
                    # Cache successful result
                    self.cache[domain] = (result, datetime.utcnow())
                    return result
            
            except Exception as e:
                logger.error(f"Adapter {adapter.name} failed for {domain}: {e}")
                continue
        
        # All adapters failed
        return DomainCheckResult(
            domain=domain,
            tld=self._extract_tld(domain),
            available=False,
            registrar="System",
            error="All checking methods failed"
        )
    
    async def check_domains(self, 
                          names: List[str], 
                          tlds: List[str],
                          max_concurrent: int = 100) -> Dict[str, Dict[str, DomainCheckResult]]:
        """
        Check multiple domain names with multiple TLDs
        
        Args:
            names: List of domain names (without TLD)
            tlds: List of TLDs to check (e.g., [".com", ".io"])
            max_concurrent: Maximum concurrent checks
        
        Returns:
            Nested dict: {name: {tld: DomainCheckResult}}
        """
        results = {}
        
        # Generate all domain combinations
        domains = []
        for name in names:
            results[name] = {}
            for tld in tlds:
                # Ensure TLD starts with dot
                if not tld.startswith("."):
                    tld = f".{tld}"
                
                domain = f"{name}{tld}"
                domains.append((name, tld, domain))
        
        # Check domains concurrently
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def check_with_semaphore(name: str, tld: str, domain: str):
            async with semaphore:
                result = await self.check_domain(domain)
                results[name][tld] = result
        
        # Create tasks
        tasks = [
            check_with_semaphore(name, tld, domain)
            for name, tld, domain in domains
        ]
        
        # Execute with progress logging
        total = len(tasks)
        completed = 0
        
        with PerformanceTimer(f"Checking {total} domain combinations"):
            for i in range(0, len(tasks), 100):
                batch = tasks[i:i + 100]
                await asyncio.gather(*batch)
                completed += len(batch)
                logger.info(f"Domain check progress: {completed}/{total}")
        
        return results
    
    async def find_available_alternatives(self, 
                                        base_name: str, 
                                        preferred_tlds: List[str]) -> List[DomainCheckResult]:
        """Find available alternatives for a domain name"""
        alternatives = []
        
        # Generate variations
        variations = self._generate_variations(base_name)
        
        # Check all combinations
        results = await self.check_domains(variations, preferred_tlds, max_concurrent=50)
        
        # Collect available domains
        for name, tld_results in results.items():
            for tld, result in tld_results.items():
                if result.available and not result.error:
                    alternatives.append(result)
        
        # Sort by desirability (shorter names, popular TLDs first)
        alternatives.sort(key=lambda r: (
            len(r.domain),
            0 if r.tld in [".com", ".io", ".ai"] else 1,
            r.price or 999999
        ))
        
        return alternatives
    
    def _generate_variations(self, base_name: str) -> List[str]:
        """Generate variations of a domain name"""
        variations = [base_name]
        
        # Add common prefixes
        prefixes = ["get", "try", "my", "the", "go", "use"]
        for prefix in prefixes:
            variations.append(f"{prefix}{base_name}")
        
        # Add common suffixes
        suffixes = ["app", "io", "hq", "hub", "lab", "pro", "now"]
        for suffix in suffixes:
            variations.append(f"{base_name}{suffix}")
        
        # Add numbers
        for num in ["2", "3", "4", "365", "247", "101"]:
            variations.append(f"{base_name}{num}")
        
        # Remove duplicates and limit
        return list(set(variations))[:20]
    
    def _extract_tld(self, domain: str) -> str:
        """Extract TLD from domain"""
        parts = domain.split(".", 1)
        return f".{parts[1]}" if len(parts) > 1 else ""
    
    def get_cache_stats(self) -> Dict[str, any]:
        """Get cache statistics"""
        now = datetime.utcnow()
        valid_entries = sum(
            1 for _, (_, cached_time) in self.cache.items()
            if now - cached_time < timedelta(seconds=self.cache_ttl)
        )
        
        return {
            "total_entries": len(self.cache),
            "valid_entries": valid_entries,
            "expired_entries": len(self.cache) - valid_entries,
            "cache_ttl_seconds": self.cache_ttl
        }
    
    def clear_cache(self):
        """Clear the cache"""
        self.cache.clear()
        logger.info("Domain availability cache cleared")