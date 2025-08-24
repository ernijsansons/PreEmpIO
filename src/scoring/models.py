"""Data models for scoring system"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

import numpy as np


@dataclass
class DomainFeatures:
    """Features extracted from a domain name"""
    # Basic features
    length: int
    word_count: int
    has_numbers: bool
    has_hyphens: bool
    
    # Linguistic features
    pronounceability_score: float
    memorability_score: float
    typability_score: float
    
    # Semantic features
    keyword_relevance: float
    industry_alignment: float
    sentiment_score: float
    
    # Market features
    tld_premium_score: float
    similar_sales_avg: float
    
    # Technical features
    seo_friendliness: float
    brandability_index: float
    
    # Phonetic features
    syllable_count: int
    phonetic_complexity: float
    
    # Optional features (must be last)
    search_volume: Optional[int] = None
    
    def to_array(self) -> np.ndarray:
        """Convert features to numpy array for ML models"""
        return np.array([
            self.length,
            self.word_count,
            float(self.has_numbers),
            float(self.has_hyphens),
            self.pronounceability_score,
            self.memorability_score,
            self.typability_score,
            self.keyword_relevance,
            self.industry_alignment,
            self.sentiment_score,
            self.tld_premium_score,
            self.similar_sales_avg,
            self.search_volume or 0,
            self.seo_friendliness,
            self.brandability_index,
            self.syllable_count,
            self.phonetic_complexity
        ])


@dataclass
class DomainScore:
    """Complete scoring results for a domain"""
    domain: str
    overall_score: float  # 0-100
    investment_grade: str  # AAA, AA, A, BBB, BB, B, CCC
    
    # Component scores (0-100)
    market_score: float
    brand_score: float
    technical_score: float
    risk_score: float
    
    # Predictions
    predicted_value: float
    confidence_interval: tuple[float, float]
    roi_projection: float  # Expected ROI %
    time_to_profit: int  # Months
    
    # Risk factors
    trademark_risk: float
    market_saturation: float
    technical_issues: List[str] = field(default_factory=list)
    
    # Recommendations
    recommended_actions: List[str] = field(default_factory=list)
    similar_domains: List[Dict[str, any]] = field(default_factory=list)
    
    # Metadata
    scored_at: datetime = field(default_factory=datetime.utcnow)
    model_version: str = "1.0"
    
    @property
    def is_premium(self) -> bool:
        """Check if domain qualifies as premium"""
        return self.overall_score >= 80 and self.investment_grade in ["AAA", "AA", "A"]
    
    @property
    def risk_adjusted_score(self) -> float:
        """Calculate risk-adjusted score"""
        return self.overall_score * (1 - self.risk_score / 100)


@dataclass
class MarketComparable:
    """Comparable domain sale data"""
    domain: str
    sale_price: float
    sale_date: datetime
    similarity_score: float
    venue: str  # Where it was sold
    
    @property
    def days_ago(self) -> int:
        """Days since sale"""
        return (datetime.utcnow() - self.sale_date).days
    
    @property
    def adjusted_price(self) -> float:
        """Price adjusted for time decay"""
        # Simple 10% annual appreciation
        years = self.days_ago / 365
        return self.sale_price * (1.1 ** years)


@dataclass
class PortfolioAnalysis:
    """Analysis of a domain portfolio"""
    total_domains: int
    total_value: float
    total_cost: float
    
    # Portfolio metrics
    average_score: float
    risk_score: float
    diversification_score: float
    liquidity_score: float
    
    # Performance
    current_roi: float
    projected_annual_return: float
    sharpe_ratio: float
    
    # Composition
    grade_distribution: Dict[str, int]
    tld_distribution: Dict[str, int]
    industry_distribution: Dict[str, int]
    
    # Recommendations
    rebalancing_suggestions: List[Dict[str, any]] = field(default_factory=list)
    sell_candidates: List[str] = field(default_factory=list)
    buy_opportunities: List[str] = field(default_factory=list)
    
    @property
    def total_profit(self) -> float:
        """Total profit/loss"""
        return self.total_value - self.total_cost
    
    @property
    def profit_margin(self) -> float:
        """Profit margin percentage"""
        if self.total_cost == 0:
            return 0
        return (self.total_profit / self.total_cost) * 100


@dataclass
class PricePoint:
    """Historical price point for trend analysis"""
    date: datetime
    price: float
    volume: int
    source: str


@dataclass
class MarketTrend:
    """Market trend analysis"""
    trend_direction: str  # "up", "down", "stable"
    trend_strength: float  # 0-1
    momentum: float
    volatility: float
    
    # Time series data
    historical_prices: List[PricePoint]
    
    # Predictions
    next_month_forecast: float
    next_quarter_forecast: float
    next_year_forecast: float
    
    # Market indicators
    market_cap: float
    trade_volume: float
    liquidity_index: float


@dataclass
class InvestmentRecommendation:
    """Detailed investment recommendation"""
    action: str  # "strong_buy", "buy", "hold", "sell", "strong_sell"
    confidence: float  # 0-1
    
    # Rationale
    primary_factors: List[str]
    risk_factors: List[str]
    opportunity_factors: List[str]
    
    # Timing
    optimal_holding_period: int  # months
    entry_price_target: float
    exit_price_target: float
    stop_loss_price: float
    
    # Portfolio impact
    portfolio_weight_recommendation: float  # percentage
    correlation_with_portfolio: float
    
    # Action items
    immediate_actions: List[str]
    monitoring_triggers: List[Dict[str, any]]
    
    @property
    def expected_return(self) -> float:
        """Expected return percentage"""
        if self.entry_price_target == 0:
            return 0
        return ((self.exit_price_target - self.entry_price_target) / 
                self.entry_price_target * 100)