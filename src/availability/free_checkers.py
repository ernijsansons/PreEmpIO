"""Free domain availability checkers using DNS and RDAP"""

import asyncio
import socket
import aiohttp
import dns.resolver
import dns.asyncresolver
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from loguru import logger

from .base import DomainChecker, CheckResult
from ..utils.retry import retry_domain_check, retry_with_backoff


class DNSChecker(DomainChecker):
    """Free domain checker using DNS resolution"""
    
    def __init__(self):
        super().__init__("DNS")
        self.resolver = dns.asyncresolver.Resolver()
        self.resolver.timeout = 3.0
        self.resolver.lifetime = 3.0
    
    @retry_domain_check
    async def check_domain(self, domain: str) -> CheckResult:
        """Check if domain exists using DNS"""
        try:
            # Try to resolve A record
            try:
                await self.resolver.resolve(domain, 'A')
                # Domain exists
                return CheckResult(
                    domain=domain,
                    available=False,
                    checker="DNS",
                    timestamp=datetime.now(),
                    raw_response="DNS A record found"
                )
            except dns.resolver.NXDOMAIN:
                # Domain doesn't exist - might be available
                return CheckResult(
                    domain=domain,
                    available=True,
                    checker="DNS",
                    timestamp=datetime.now(),
                    raw_response="NXDOMAIN - Domain not found"
                )
            except (dns.resolver.NoAnswer, dns.resolver.Timeout):
                # No answer or timeout - inconclusive
                return CheckResult(
                    domain=domain,
                    available=None,  # Unknown
                    checker="DNS",
                    timestamp=datetime.now(),
                    error="No DNS answer or timeout"
                )
                
        except Exception as e:
            logger.error(f"DNS check error for {domain}: {e}")
            return CheckResult(
                domain=domain,
                available=None,
                checker="DNS",
                timestamp=datetime.now(),
                error=str(e)
            )
    
    async def check_batch(self, domains: List[str]) -> List[CheckResult]:
        """Check multiple domains concurrently"""
        tasks = [self.check_domain(domain) for domain in domains]
        return await asyncio.gather(*tasks)


class RDAPChecker(DomainChecker):
    """Free domain checker using RDAP (Registration Data Access Protocol)"""
    
    def __init__(self):
        super().__init__("RDAP")
        # RDAP bootstrap servers
        self.rdap_servers = {
            ".com": "https://rdap.verisign.com/com/v1",
            ".net": "https://rdap.verisign.com/net/v1",
            ".org": "https://rdap.publicinterestregistry.org/rdap",
            ".info": "https://rdap.afilias.net/rdap",
            ".io": "https://rdap.nic.io",
            ".ai": "https://rdap.nic.ai",
            ".dev": "https://rdap.nic.google",
            ".app": "https://rdap.nic.google",
            ".co": "https://rdap.nic.co",
            ".me": "https://rdap.nic.me",
            ".tv": "https://rdap.nic.tv",
            ".xyz": "https://rdap.centralnic.com/xyz",
        }
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def _get_rdap_server(self, domain: str) -> Optional[str]:
        """Get RDAP server for TLD"""
        parts = domain.split('.')
        if len(parts) >= 2:
            tld = f".{parts[-1]}"
            return self.rdap_servers.get(tld)
        return None
    
    async def check_domain(self, domain: str) -> CheckResult:
        """Check domain availability using RDAP"""
        rdap_server = self._get_rdap_server(domain)
        
        if not rdap_server:
            return CheckResult(
                domain=domain,
                available=None,
                checker="RDAP",
                timestamp=datetime.now(),
                error="No RDAP server for this TLD"
            )
        
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        try:
            url = f"{rdap_server}/domain/{domain}"
            
            async with self.session.get(url, timeout=5) as resp:
                if resp.status == 200:
                    # Domain exists
                    data = await resp.json()
                    return CheckResult(
                        domain=domain,
                        available=False,
                        checker="RDAP",
                        timestamp=datetime.now(),
                        raw_response=f"Domain registered: {data.get('handle', 'Unknown')}"
                    )
                elif resp.status == 404:
                    # Domain not found - likely available
                    return CheckResult(
                        domain=domain,
                        available=True,
                        checker="RDAP",
                        timestamp=datetime.now(),
                        raw_response="Domain not found in RDAP"
                    )
                else:
                    return CheckResult(
                        domain=domain,
                        available=None,
                        checker="RDAP",
                        timestamp=datetime.now(),
                        error=f"RDAP returned status {resp.status}"
                    )
                    
        except asyncio.TimeoutError:
            return CheckResult(
                domain=domain,
                available=None,
                checker="RDAP",
                timestamp=datetime.now(),
                error="RDAP timeout"
            )
        except Exception as e:
            logger.error(f"RDAP check error for {domain}: {e}")
            return CheckResult(
                domain=domain,
                available=None,
                checker="RDAP",
                timestamp=datetime.now(),
                error=str(e)
            )


class SocketChecker(DomainChecker):
    """Simple socket-based domain checker"""
    
    def __init__(self):
        super().__init__("Socket")
    
    async def check_domain(self, domain: str) -> CheckResult:
        """Check if domain resolves using socket"""
        try:
            # Try to get IP address
            loop = asyncio.get_event_loop()
            
            try:
                await loop.run_in_executor(None, socket.gethostbyname, domain)
                # Domain resolves
                return CheckResult(
                    domain=domain,
                    available=False,
                    checker="Socket",
                    timestamp=datetime.now(),
                    raw_response="Domain resolves to IP"
                )
            except socket.gaierror:
                # Domain doesn't resolve - might be available
                return CheckResult(
                    domain=domain,
                    available=True,
                    checker="Socket",
                    timestamp=datetime.now(),
                    raw_response="Domain does not resolve"
                )
                
        except Exception as e:
            logger.error(f"Socket check error for {domain}: {e}")
            return CheckResult(
                domain=domain,
                available=None,
                checker="Socket",
                timestamp=datetime.now(),
                error=str(e)
            )


class HybridFreeChecker(DomainChecker):
    """Combines multiple free checking methods for better accuracy"""
    
    def __init__(self):
        super().__init__("HybridFree")
        self.dns_checker = DNSChecker()
        self.rdap_checker = RDAPChecker()
        self.socket_checker = SocketChecker()
    
    async def check_domain(self, domain: str) -> CheckResult:
        """Check domain using multiple free methods"""
        results = []
        
        # Run checks in parallel
        async with self.rdap_checker:
            dns_task = self.dns_checker.check_domain(domain)
            rdap_task = self.rdap_checker.check_domain(domain)
            socket_task = self.socket_checker.check_domain(domain)
            
            results = await asyncio.gather(dns_task, rdap_task, socket_task)
        
        # Analyze results
        availability_votes = []
        errors = []
        
        for result in results:
            if result.available is not None:
                availability_votes.append(result.available)
            if result.error:
                errors.append(f"{result.checker}: {result.error}")
        
        # Determine final availability
        if not availability_votes:
            # All checks failed
            return CheckResult(
                domain=domain,
                available=None,
                checker="HybridFree",
                timestamp=datetime.now(),
                error="; ".join(errors)
            )
        
        # Majority vote
        available_count = sum(1 for v in availability_votes if v)
        unavailable_count = sum(1 for v in availability_votes if not v)
        
        if available_count > unavailable_count:
            available = True
            confidence = available_count / len(availability_votes)
        else:
            available = False
            confidence = unavailable_count / len(availability_votes)
        
        return CheckResult(
            domain=domain,
            available=available,
            checker="HybridFree",
            timestamp=datetime.now(),
            metadata={
                "confidence": confidence,
                "methods_used": len(availability_votes),
                "dns": results[0].available,
                "rdap": results[1].available,
                "socket": results[2].available
            }
        )


class ZoneFileChecker:
    """Check domains using zone file data (for .com/.net/.org)"""
    
    def __init__(self, zone_file_path: Optional[str] = None):
        self.zone_file_path = zone_file_path
        self.domains_set = set()
        self.loaded = False
    
    async def load_zone_file(self):
        """Load zone file data (simplified)"""
        # In production, would download and parse actual zone files
        # For now, this is a placeholder
        logger.info("Zone file checking initialized (placeholder)")
        self.loaded = True
    
    def is_registered(self, domain: str) -> Optional[bool]:
        """Check if domain is in zone file"""
        if not self.loaded:
            return None
        
        # Remove TLD
        domain_name = domain.split('.')[0]
        return domain_name.lower() in self.domains_set


def create_free_checker() -> HybridFreeChecker:
    """Create the best free domain checker"""
    return HybridFreeChecker()