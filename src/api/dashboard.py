"""FastAPI endpoints for dashboard data"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import numpy as np
import pandas as pd

from ..scoring.advanced_engine import AdvancedScoringEngine, AdvancedDomainScore
from ..trends.engine import TrendEngine
from ..availability.engine import AvailabilityEngine
from ..ml.crystal_ball import CrystalBallEngine
from ..monitoring.alerts import setup_alert_manager
from loguru import logger

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

# Global engines (initialized once)
advanced_scoring = AdvancedScoringEngine()
trend_engine = TrendEngine()
availability_engine = AvailabilityEngine()
alert_manager = setup_alert_manager()


class DashboardStats(BaseModel):
    """Main dashboard statistics"""
    total_domains_analyzed: int
    high_value_opportunities: int
    breakthrough_predictions: int
    viral_cascade_alerts: int
    vc_heat_score: float
    market_disruption_risk: float
    portfolio_value: float
    ai_confidence: float


class CrystalBallData(BaseModel):
    """Crystal ball prediction data"""
    domain: str
    breakthrough_probability: float
    time_to_mainstream: int
    peak_value: float
    market_cap_potential: float
    confidence_interval: List[float]
    inflection_points: List[Dict]
    reasoning: str


class ViralCascadeData(BaseModel):
    """Viral cascade prediction data"""
    domain: str
    viral_probability: float
    cascade_velocity: float
    platform_sequence: List[str]
    time_to_peak: int
    network_effects: Dict[str, float]


class VCIntelligenceData(BaseModel):
    """VC movement intelligence"""
    sector: str
    heat_score: float
    funding_rounds_predicted: int
    exit_potential: float
    top_investors: List[str]
    emerging_subsectors: List[str]
    investment_thesis: str


class MarketDisruptionData(BaseModel):
    """Market disruption analysis"""
    disruption_type: str
    probability: float
    impact_magnitude: float
    time_horizon: int
    affected_industries: List[str]
    early_warnings: List[str]
    opportunities: List[str]


class RealtimeUpdate(BaseModel):
    """Real-time update structure"""
    timestamp: datetime
    type: str
    data: Dict
    priority: str


# Real-time data cache
realtime_cache = {
    "last_update": None,
    "stats": None,
    "alerts": [],
    "trends": []
}


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """Get main dashboard statistics"""
    try:
        # Simulate real domain analysis (would connect to actual data)
        stats = DashboardStats(
            total_domains_analyzed=1247,
            high_value_opportunities=23,
            breakthrough_predictions=8,
            viral_cascade_alerts=5,
            vc_heat_score=78.5,
            market_disruption_risk=34.2,
            portfolio_value=2847392.50,
            ai_confidence=0.87
        )
        
        realtime_cache["stats"] = stats
        realtime_cache["last_update"] = datetime.now()
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/crystal-ball/{domain}", response_model=CrystalBallData)
async def get_crystal_ball_prediction(domain: str):
    """Get crystal ball prediction for domain"""
    try:
        # Generate synthetic trend data for demo
        trend_data = pd.DataFrame({
            'date': pd.date_range(end=datetime.now(), periods=100, freq='D'),
            'momentum': np.linspace(0.2, 0.8, 100) + np.random.normal(0, 0.05, 100),
            'value': np.linspace(20, 100, 100),
            'social_mentions': np.random.randint(100, 1000, 100)
        })
        
        market_context = {
            'github_stars': 15000,
            'social_mentions': 50000,
            'vc_funding': 25000000,
            'bull_market': True
        }
        
        # Get crystal ball prediction
        prediction = await advanced_scoring.crystal_ball.predict_future(
            domain.split('.')[0], trend_data, market_context
        )
        
        return CrystalBallData(
            domain=domain,
            breakthrough_probability=prediction.breakthrough_probability,
            time_to_mainstream=prediction.time_to_mainstream,
            peak_value=prediction.peak_value_prediction,
            market_cap_potential=prediction.market_cap_potential,
            confidence_interval=[prediction.confidence_interval[0], prediction.confidence_interval[1]],
            inflection_points=[
                {
                    "event": "Market acceleration",
                    "date": (datetime.now() + timedelta(days=prediction.time_to_mainstream * 0.3)).isoformat(),
                    "probability": 0.8
                }
            ],
            reasoning=prediction.reasoning
        )
        
    except Exception as e:
        logger.error(f"Error getting crystal ball prediction for {domain}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/viral-cascade/{domain}", response_model=ViralCascadeData)
async def get_viral_cascade_prediction(domain: str):
    """Get viral cascade prediction for domain"""
    try:
        viral_signals = {
            'novelty_score': 0.8,
            'emotional_score': 0.7,
            'share_score': 0.9,
            'timing_score': 0.75
        }
        
        prediction = await advanced_scoring.viral_engine.predict_viral_cascade(
            domain.split('.')[0], viral_signals
        )
        
        return ViralCascadeData(
            domain=domain,
            viral_probability=prediction.viral_probability,
            cascade_velocity=prediction.cascade_velocity,
            platform_sequence=prediction.platform_sequence,
            time_to_peak=prediction.time_to_peak,
            network_effects=prediction.network_effects
        )
        
    except Exception as e:
        logger.error(f"Error getting viral cascade prediction for {domain}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/vc-intelligence/{sector}", response_model=VCIntelligenceData)
async def get_vc_intelligence(sector: str):
    """Get VC movement intelligence for sector"""
    try:
        market_data = {
            'recent_deals': [],
            'bull_market': True,
            'ipo_window_open': True,
            'risk_appetite': 0.8
        }
        
        prediction = await advanced_scoring.vc_tracker.track_vc_movements(
            sector, market_data
        )
        
        return VCIntelligenceData(
            sector=sector,
            heat_score=prediction.investment_heat_score,
            funding_rounds_predicted=prediction.predicted_funding_rounds,
            exit_potential=prediction.exit_potential,
            top_investors=prediction.top_investors,
            emerging_subsectors=prediction.emerging_subsectors,
            investment_thesis=prediction.investment_thesis
        )
        
    except Exception as e:
        logger.error(f"Error getting VC intelligence for {sector}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/market-disruption/{trend}", response_model=MarketDisruptionData)
async def get_market_disruption(trend: str):
    """Get market disruption analysis"""
    try:
        # Generate sample trend data
        trend_data = pd.DataFrame({
            'date': pd.date_range(end=datetime.now(), periods=100, freq='D'),
            'value': np.cumsum(np.random.normal(1, 0.2, 100)),
            'momentum': np.random.beta(2, 5, 100)
        })
        
        signals = {
            'technology_advancement': 0.85,
            'market_readiness': 0.75,
            'regulatory_change': 0.4
        }
        
        prediction = await advanced_scoring.disruption_detector.detect_disruption(
            trend_data, signals, trend
        )
        
        return MarketDisruptionData(
            disruption_type=prediction.disruption_type,
            probability=prediction.probability,
            impact_magnitude=prediction.impact_magnitude,
            time_horizon=prediction.time_horizon,
            affected_industries=prediction.affected_industries,
            early_warnings=prediction.early_warning_signals,
            opportunities=prediction.opportunity_areas
        )
        
    except Exception as e:
        logger.error(f"Error getting market disruption for {trend}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trending-domains")
async def get_trending_domains():
    """Get current trending domains with scores"""
    try:
        # Generate sample trending domains
        domains = [
            {
                "domain": "quantumai.com",
                "score": 94.5,
                "trend": "quantum computing",
                "breakthrough_prob": 0.89,
                "viral_prob": 0.67,
                "vc_heat": 85.2,
                "change_24h": +12.5
            },
            {
                "domain": "neuralcode.ai",
                "score": 91.2,
                "trend": "ai coding",
                "breakthrough_prob": 0.84,
                "viral_prob": 0.73,
                "vc_heat": 78.9,
                "change_24h": +8.3
            },
            {
                "domain": "fusionpower.io",
                "score": 88.7,
                "trend": "fusion energy",
                "breakthrough_prob": 0.76,
                "viral_prob": 0.45,
                "vc_heat": 82.1,
                "change_24h": +15.2
            },
            {
                "domain": "metahealth.co",
                "score": 86.4,
                "trend": "digital health",
                "breakthrough_prob": 0.71,
                "viral_prob": 0.58,
                "vc_heat": 74.6,
                "change_24h": +5.7
            },
            {
                "domain": "climatetech.fund",
                "score": 84.1,
                "trend": "climate technology",
                "breakthrough_prob": 0.68,
                "viral_prob": 0.52,
                "vc_heat": 69.3,
                "change_24h": +3.2
            }
        ]
        
        return {"domains": domains, "last_updated": datetime.now()}
        
    except Exception as e:
        logger.error(f"Error getting trending domains: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts")
async def get_recent_alerts():
    """Get recent alerts and notifications"""
    try:
        alerts = [
            {
                "id": "alert_001",
                "type": "breakthrough",
                "priority": "high",
                "title": "🚨 High Breakthrough Probability Detected",
                "message": "quantumai.com showing 89% breakthrough probability",
                "timestamp": datetime.now() - timedelta(minutes=5),
                "data": {"domain": "quantumai.com", "probability": 0.89}
            },
            {
                "id": "alert_002",
                "type": "viral",
                "priority": "medium",
                "title": "📈 Viral Cascade Potential",
                "message": "neuralcode.ai approaching viral threshold",
                "timestamp": datetime.now() - timedelta(minutes=15),
                "data": {"domain": "neuralcode.ai", "viral_score": 0.73}
            },
            {
                "id": "alert_003",
                "type": "vc_movement",
                "priority": "high",
                "title": "💰 VC Heat Spike",
                "message": "AI sector showing 85% heat score",
                "timestamp": datetime.now() - timedelta(minutes=22),
                "data": {"sector": "ai", "heat_score": 85.2}
            }
        ]
        
        return {"alerts": alerts}
        
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/market-overview")
async def get_market_overview():
    """Get overall market overview data"""
    try:
        # Generate time series data for charts
        dates = [(datetime.now() - timedelta(days=30-i)).isoformat() for i in range(30)]
        
        market_data = {
            "domain_values": {
                "dates": dates,
                "values": [50000 + i*1000 + np.random.randint(-2000, 3000) for i in range(30)]
            },
            "trend_momentum": {
                "dates": dates,
                "ai": [0.6 + i*0.01 + np.random.normal(0, 0.02) for i in range(30)],
                "crypto": [0.4 + i*0.005 + np.random.normal(0, 0.03) for i in range(30)],
                "biotech": [0.5 + i*0.008 + np.random.normal(0, 0.02) for i in range(30)]
            },
            "vc_activity": {
                "dates": dates,
                "funding_volume": [100 + i*5 + np.random.randint(-10, 15) for i in range(30)],
                "deal_count": [20 + i//3 + np.random.randint(-3, 5) for i in range(30)]
            },
            "sectors": [
                {"name": "AI/ML", "value": 35.2, "change": +2.4},
                {"name": "Crypto/Web3", "value": 18.7, "change": -1.2},
                {"name": "Climate Tech", "value": 15.3, "change": +3.1},
                {"name": "Biotech", "value": 12.8, "change": +1.8},
                {"name": "Fintech", "value": 10.9, "change": -0.5},
                {"name": "Other", "value": 7.1, "change": +0.3}
            ]
        }
        
        return market_data
        
    except Exception as e:
        logger.error(f"Error getting market overview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-domain")
async def analyze_domain(domain: str, background_tasks: BackgroundTasks):
    """Trigger comprehensive domain analysis"""
    try:
        # Start background analysis
        background_tasks.add_task(run_full_analysis, domain)
        
        return {
            "message": f"Analysis started for {domain}",
            "status": "processing",
            "estimated_time": "2-3 minutes"
        }
        
    except Exception as e:
        logger.error(f"Error starting analysis for {domain}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def run_full_analysis(domain: str):
    """Run full analysis pipeline for domain"""
    try:
        logger.info(f"Starting full analysis for {domain}")
        
        # This would run the complete analysis pipeline
        advanced_score = await advanced_scoring.score_with_crystal_ball(domain)
        
        # Send alert if high value
        if advanced_score.overall_score >= 85:
            await alert_manager.send_alert(
                "domain_available",
                "critical",
                f"🎯 Premium Domain Alert: {domain}",
                f"Domain {domain} scored {advanced_score.overall_score:.1f}/100",
                {
                    "domain": domain,
                    "score": advanced_score.overall_score,
                    "breakthrough_prob": advanced_score.breakthrough_probability
                }
            )
        
        logger.info(f"Completed analysis for {domain}")
        
    except Exception as e:
        logger.error(f"Error in full analysis for {domain}: {e}")


@router.websocket("/ws")
async def websocket_endpoint(websocket):
    """WebSocket endpoint for real-time updates"""
    await websocket.accept()
    try:
        while True:
            # Send real-time updates every 5 seconds
            await asyncio.sleep(5)
            
            update = RealtimeUpdate(
                timestamp=datetime.now(),
                type="stats_update",
                data={
                    "vc_heat": np.random.uniform(70, 90),
                    "disruption_risk": np.random.uniform(20, 50),
                    "new_opportunities": np.random.randint(0, 3)
                },
                priority="low"
            )
            
            await websocket.send_json(update.dict())
            
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await websocket.close()