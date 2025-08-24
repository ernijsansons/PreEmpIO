"""Base classes for domain availability checking"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class CheckResult:
    """Result of a domain availability check"""
    domain: str
    tld: str
    available: bool
    price: Optional[str] = None
    registrar: Optional[str] = None
    error: Optional[str] = None
    
    def __post_init__(self):
        if self.price is None:
            self.price = "Unknown"
        if self.registrar is None:
            self.registrar = "Unknown"


class DomainChecker(ABC):
    """Abstract base class for domain availability checkers"""
    
    def __init__(self, name: str = "BaseChecker"):
        self.name = name
    
    @abstractmethod
    async def check_domain(self, domain: str) -> CheckResult:
        """Check if a single domain is available"""
        pass
    
    async def check_batch(self, domains: List[str]) -> List[CheckResult]:
        """Check multiple domains (default implementation)"""
        results = []
        for domain in domains:
            try:
                result = await self.check_domain(domain)
                results.append(result)
            except Exception as e:
                results.append(CheckResult(
                    domain=domain,
                    tld="",
                    available=False,
                    error=str(e)
                ))
        return results
