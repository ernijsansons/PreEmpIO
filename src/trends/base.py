"""Base classes for trend sources"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from loguru import logger


@dataclass
class TrendSignal:
    """Represents a trend signal from a data source"""
    term: str
    score: float  # 0.0 to 1.0
    source: str
    timestamp: datetime
    metadata: Dict[str, any] = None
    confidence: float = 1.0
    
    def __post_init__(self):
        # Ensure score is in valid range
        self.score = max(0.0, min(1.0, self.score))
        self.confidence = max(0.0, min(1.0, self.confidence))
        
        if self.metadata is None:
            self.metadata = {}


@dataclass
class TrendPrediction:
    """Predicted trend with multiple signals"""
    term: str
    current_momentum: float
    predicted_momentum: float
    confidence: float
    signals: List[TrendSignal]
    growth_potential: float = 0.0
    investment_score: float = 0.0
    metadata: Dict[str, any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        # Calculate growth potential if not set
        if self.growth_potential == 0.0:
            if self.current_momentum >= self.predicted_momentum:
                self.growth_potential = 0.0
            else:
                self.growth_potential = min(1.0, (self.predicted_momentum - self.current_momentum) / (1.0 - self.current_momentum))
        
        # Calculate investment score if not set
        if self.investment_score == 0.0:
            self.investment_score = (
                0.3 * self.predicted_momentum +
                0.3 * self.growth_potential +
                0.2 * self.confidence +
                0.2 * (1.0 - self.current_momentum)  # Prefer undiscovered trends
            )


class TrendSource(ABC):
    """Abstract base class for trend data sources"""
    
    def __init__(self, name: str, weight: float = 1.0):
        self.name = name
        self.weight = weight
        self._cache = {}
    
    @abstractmethod
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch trend signals for given terms"""
        pass
    
    @abstractmethod
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover new trending terms based on seed terms"""
        pass
    
    def normalize_score(self, raw_score: float, min_val: float = 0, max_val: float = 100) -> float:
        """Normalize a score to 0-1 range"""
        if max_val <= min_val:
            return 0.5
        return max(0.0, min(1.0, (raw_score - min_val) / (max_val - min_val)))
    
    def log_error(self, error: Exception, context: str = ""):
        """Log errors with context"""
        logger.error(f"{self.name} error {context}: {error}")
    
    def log_success(self, count: int, operation: str = "fetch"):
        """Log successful operations"""
        logger.info(f"{self.name} {operation}: {count} items")


class CompositeTrendSource(TrendSource):
    """Combines multiple trend sources"""
    
    def __init__(self, name: str, sources: List[TrendSource]):
        super().__init__(name)
        self.sources = sources
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch signals from all sources and aggregate"""
        all_signals = []
        
        for source in self.sources:
            try:
                signals = await source.fetch_signals(terms)
                all_signals.extend(signals)
            except Exception as e:
                self.log_error(e, f"fetching from {source.name}")
        
        return all_signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trends from all sources"""
        all_trends = set()
        
        for source in self.sources:
            try:
                trends = await source.discover_trends(seed_terms, limit)
                all_trends.update(trends)
            except Exception as e:
                self.log_error(e, f"discovering from {source.name}")
        
        return list(all_trends)[:limit]