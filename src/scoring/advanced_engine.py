"""Advanced AI-powered scoring engine with crystal ball predictions"""

import asyncio
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta

from loguru import logger

from .engine import ScoringEngine
from ..ml.crystal_ball import CrystalBallEngine, CrystalBallPrediction
from ..ml.viral_cascade import ViralCascadeEngine, ViralCascadePrediction
from ..ml.vc_tracker import VCMovementTracker, VCMovementPrediction
from ..ml.disruption_detector import MarketDisruptionDetector, DisruptionPrediction
from ..trends.base import TrendPrediction
from ..availability.engine import AvailabilityReport


@dataclass
class AdvancedDomainScore:
    """Enhanced domain score with AI predictions"""
    # Base scoring
    domain: str
    overall_score: float
    investment_grade: str
    
    # Crystal ball predictions
    breakthrough_probability: float
    time_to_mainstream: int
    peak_value_prediction: float
    market_cap_potential: float
    
    # Viral predictions
    viral_probability: float
    cascade_velocity: float
    influencer_threshold: int
    
    # VC predictions
    vc_heat_score: float
    predicted_funding_rounds: int
    exit_potential: float
    
    # Disruption predictions
    disruption_probability: float
    disruption_type: str
    affected_industries: List[str]
    
    # Investment metrics
    ai_confidence_score: float
    risk_adjusted_return: float
    optimal_holding_period: int
    
    # Strategic insights
    market_timing_score: float  # 0-100 how good the timing is
    competitive_advantage: str
    moat_strength: float  # 0-100 defensibility
    
    # Actionable intelligence
    immediate_actions: List[str]
    monitoring_triggers: List[Dict]
    exit_strategies: List[Dict]


class AdvancedScoringEngine:
    """Crystal ball scoring engine with advanced AI predictions"""
    
    def __init__(self):
        # Base scoring engine
        self.base_engine = ScoringEngine()
        
        # Advanced ML engines
        self.crystal_ball = CrystalBallEngine()
        self.viral_engine = ViralCascadeEngine()
        self.vc_tracker = VCMovementTracker()
        self.disruption_detector = MarketDisruptionDetector()
        
        # Historical data cache
        self.historical_cache = {}
        
    async def score_with_crystal_ball(self,
                                    domain: str,
                                    availability: Optional[AvailabilityReport] = None,
                                    trend_data: Optional[pd.DataFrame] = None,
                                    market_context: Optional[Dict] = None) -> AdvancedDomainScore:
        """Score domain with full AI crystal ball analysis"""
        
        # Get base score
        base_trend = self._create_trend_from_data(trend_data) if trend_data is not None else None
        base_score = self.base_engine.score_domain(domain, availability, base_trend)
        
        # Prepare data for ML predictions
        if trend_data is None:
            trend_data = self._generate_synthetic_trend_data(domain)
        
        if market_context is None:
            market_context = self._generate_market_context(domain, base_score)
        
        # Extract trend name from domain
        trend_name = domain.split('.')[0]
        
        # Run all predictions in parallel
        tasks = [
            self.crystal_ball.predict_future(trend_name, trend_data, market_context),
            self.viral_engine.predict_viral_cascade(trend_name, self._extract_viral_signals(market_context)),
            self.vc_tracker.track_vc_movements(self._map_to_sector(trend_name), market_context),
            self.disruption_detector.detect_disruption(trend_data, market_context, trend_name)
        ]
        
        crystal_pred, viral_pred, vc_pred, disruption_pred = await asyncio.gather(*tasks)
        
        # Calculate advanced metrics
        ai_confidence = self._calculate_ai_confidence(
            crystal_pred, viral_pred, vc_pred, disruption_pred
        )
        
        risk_adjusted_return = self._calculate_risk_adjusted_return(
            base_score, crystal_pred, vc_pred
        )
        
        optimal_holding = self._calculate_optimal_holding_period(
            crystal_pred, viral_pred, vc_pred
        )
        
        market_timing = self._calculate_market_timing_score(
            crystal_pred, vc_pred, disruption_pred
        )
        
        competitive_advantage = self._identify_competitive_advantage(
            domain, base_score, crystal_pred
        )
        
        moat_strength = self._calculate_moat_strength(
            base_score, crystal_pred, disruption_pred
        )
        
        # Generate strategic actions
        immediate_actions = self._generate_immediate_actions(
            base_score, crystal_pred, viral_pred, vc_pred
        )
        
        monitoring_triggers = self._generate_monitoring_triggers(
            crystal_pred, viral_pred, disruption_pred
        )
        
        exit_strategies = self._generate_exit_strategies(
            crystal_pred, vc_pred, optimal_holding
        )
        
        return AdvancedDomainScore(
            domain=domain,
            overall_score=base_score.overall_score,
            investment_grade=base_score.investment_grade,
            
            # Crystal ball
            breakthrough_probability=crystal_pred.breakthrough_probability,
            time_to_mainstream=crystal_pred.time_to_mainstream,
            peak_value_prediction=crystal_pred.peak_value_prediction,
            market_cap_potential=crystal_pred.market_cap_potential,
            
            # Viral
            viral_probability=viral_pred.viral_probability,
            cascade_velocity=viral_pred.cascade_velocity,
            influencer_threshold=viral_pred.influencer_threshold,
            
            # VC
            vc_heat_score=vc_pred.investment_heat_score,
            predicted_funding_rounds=vc_pred.predicted_funding_rounds,
            exit_potential=vc_pred.exit_potential,
            
            # Disruption
            disruption_probability=disruption_pred.probability,
            disruption_type=disruption_pred.disruption_type,
            affected_industries=disruption_pred.affected_industries,
            
            # Metrics
            ai_confidence_score=ai_confidence,
            risk_adjusted_return=risk_adjusted_return,
            optimal_holding_period=optimal_holding,
            
            # Strategic
            market_timing_score=market_timing,
            competitive_advantage=competitive_advantage,
            moat_strength=moat_strength,
            
            # Actions
            immediate_actions=immediate_actions,
            monitoring_triggers=monitoring_triggers,
            exit_strategies=exit_strategies
        )
    
    def _create_trend_from_data(self, trend_data: pd.DataFrame) -> TrendPrediction:
        """Convert trend data to TrendPrediction object"""
        if len(trend_data) == 0:
            return None
            
        current_momentum = trend_data['momentum'].iloc[-1] if 'momentum' in trend_data else 0.5
        
        # Calculate predicted momentum
        if len(trend_data) > 10:
            recent_growth = (trend_data['momentum'].iloc[-1] - trend_data['momentum'].iloc[-10]) / 10
            predicted_momentum = min(1.0, current_momentum + recent_growth * 30)
        else:
            predicted_momentum = current_momentum * 1.2
            
        return TrendPrediction(
            term=str(trend_data.index[0]) if hasattr(trend_data, 'index') else "trend",
            current_momentum=current_momentum,
            predicted_momentum=predicted_momentum,
            confidence_score=0.7,
            growth_potential=predicted_momentum - current_momentum,
            emerging_contexts=[],
            source_signals={}
        )
    
    def _generate_synthetic_trend_data(self, domain: str) -> pd.DataFrame:
        """Generate synthetic trend data for new domains"""
        # Create 100 days of synthetic data
        dates = pd.date_range(end=datetime.now(), periods=100, freq='D')
        
        # Generate momentum based on domain characteristics
        base_momentum = 0.3
        if len(domain.split('.')[0]) <= 6:
            base_momentum += 0.2
        if any(hot in domain.lower() for hot in ['ai', 'crypto', 'quantum', 'bio']):
            base_momentum += 0.3
            
        # Add growth trend
        momentum = np.linspace(base_momentum * 0.5, base_momentum, 100)
        
        # Add realistic noise
        noise = np.random.normal(0, 0.05, 100)
        momentum = np.clip(momentum + noise, 0, 1)
        
        return pd.DataFrame({
            'date': dates,
            'momentum': momentum,
            'value': momentum * 100,
            'social_mentions': (momentum * 1000).astype(int)
        })
    
    def _generate_market_context(self, domain: str, base_score) -> Dict:
        """Generate market context for predictions"""
        return {
            'github_stars': int(base_score.market_score * 200),
            'social_mentions': int(base_score.market_score * 500),
            'news_articles': int(base_score.market_score * 2),
            'research_papers': int(base_score.technical_score * 0.5),
            'vc_funding': int(base_score.market_score * 500000),
            'competitor_count': max(5, 20 - int(base_score.overall_score / 5)),
            'complexity_score': 1 - base_score.brand_score / 100,
            'engagement_rate': base_score.brand_score / 100 * 3,
            'bull_market': True,  # Optimistic by default
            'ipo_window_open': base_score.overall_score > 70,
            'ma_activity_high': base_score.market_score > 60,
            'risk_appetite': 0.7
        }
    
    def _extract_viral_signals(self, market_context: Dict) -> Dict:
        """Extract signals for viral prediction"""
        return {
            'novelty_score': min(1.0, market_context.get('research_papers', 0) / 10),
            'emotional_score': market_context.get('engagement_rate', 0.5),
            'share_score': min(1.0, market_context.get('social_mentions', 0) / 10000),
            'timing_score': 0.7 if market_context.get('bull_market', False) else 0.4,
            'simplicity_score': 1 - market_context.get('complexity_score', 0.5),
            'controversy_score': 0.3,  # Default moderate
            'content_quality': 0.7,
            'cultural_relevance': 0.6,
            'news_correlation': min(1.0, market_context.get('news_articles', 0) / 100),
            'celebrity_interest': 0.3,
            'algorithm_friendly': True,
            'meme_potential': 0.5
        }
    
    def _map_to_sector(self, trend_name: str) -> str:
        """Map trend to investment sector"""
        sector_map = {
            'ai': 'ai',
            'ml': 'ai',
            'crypto': 'crypto',
            'blockchain': 'crypto',
            'bio': 'biotech',
            'health': 'healthtech',
            'fin': 'fintech',
            'pay': 'fintech',
            'edu': 'edtech',
            'clean': 'climate',
            'green': 'climate'
        }
        
        trend_lower = trend_name.lower()
        for key, sector in sector_map.items():
            if key in trend_lower:
                return sector
                
        return 'tech'  # Default
    
    def _calculate_ai_confidence(self,
                               crystal: CrystalBallPrediction,
                               viral: ViralCascadePrediction,
                               vc: VCMovementPrediction,
                               disruption: DisruptionPrediction) -> float:
        """Calculate overall AI confidence in predictions"""
        
        # Base confidence from crystal ball
        base_confidence = crystal.confidence_interval[1] - crystal.confidence_interval[0]
        base_confidence = 1 - base_confidence  # Lower interval = higher confidence
        
        # Adjust for prediction agreement
        predictions = [
            crystal.breakthrough_probability,
            viral.viral_probability,
            vc.investment_heat_score / 100,
            disruption.probability
        ]
        
        # Calculate standard deviation of predictions
        pred_std = np.std(predictions)
        agreement_score = 1 - min(1.0, pred_std * 2)
        
        # Combine confidence metrics
        ai_confidence = (
            base_confidence * 0.4 +
            agreement_score * 0.3 +
            disruption.confidence_score * 0.3
        )
        
        return ai_confidence
    
    def _calculate_risk_adjusted_return(self,
                                      base_score,
                                      crystal: CrystalBallPrediction,
                                      vc: VCMovementPrediction) -> float:
        """Calculate risk-adjusted return (Sharpe-like ratio)"""
        
        # Expected return
        current_value = base_score.predicted_value
        future_value = crystal.peak_value_prediction
        
        expected_return = (future_value - current_value) / current_value * 100
        
        # Risk factors
        risk_factors = [
            base_score.risk_score / 100,
            1 - crystal.confidence_interval[0],  # Uncertainty
            1 - vc.exit_potential,  # Exit risk
            base_score.trademark_risk
        ]
        
        total_risk = np.mean(risk_factors)
        
        # Risk-adjusted return
        risk_free_rate = 3  # 3% annual
        
        if total_risk > 0:
            risk_adjusted = (expected_return - risk_free_rate) / total_risk
        else:
            risk_adjusted = expected_return
            
        return risk_adjusted
    
    def _calculate_optimal_holding_period(self,
                                        crystal: CrystalBallPrediction,
                                        viral: ViralCascadePrediction,
                                        vc: VCMovementPrediction) -> int:
        """Calculate optimal holding period in months"""
        
        # Crystal ball timeline
        crystal_months = crystal.time_to_mainstream / 30
        
        # Viral timeline
        viral_months = viral.time_to_peak / 30
        
        # VC exit timeline
        vc_months = vc.time_to_liquidity
        
        # Weight different timelines
        weighted_months = (
            crystal_months * 0.5 +
            viral_months * 0.2 +
            vc_months * 0.3
        )
        
        # Add buffer for market timing
        optimal_months = int(weighted_months * 1.2)
        
        # Cap at reasonable limits
        return max(6, min(60, optimal_months))
    
    def _calculate_market_timing_score(self,
                                     crystal: CrystalBallPrediction,
                                     vc: VCMovementPrediction,
                                     disruption: DisruptionPrediction) -> float:
        """Calculate how good the market timing is (0-100)"""
        
        score = 50  # Base score
        
        # Crystal ball timing
        if crystal.time_to_mainstream < 180:  # Less than 6 months
            score += 20
        elif crystal.time_to_mainstream < 365:  # Less than 1 year
            score += 10
        else:
            score -= 10
            
        # VC heat
        if vc.investment_heat_score > 80:
            score += 15
        elif vc.investment_heat_score > 60:
            score += 10
        elif vc.investment_heat_score < 30:
            score -= 10
            
        # Disruption timing
        if disruption.time_horizon < 180:
            score += 15
        elif disruption.time_horizon < 365:
            score += 5
            
        # Investment window
        now = datetime.now()
        if crystal.investment_window[0] <= now <= crystal.investment_window[1]:
            score += 10
            
        return max(0, min(100, score))
    
    def _identify_competitive_advantage(self,
                                      domain: str,
                                      base_score,
                                      crystal: CrystalBallPrediction) -> str:
        """Identify main competitive advantage"""
        
        advantages = []
        
        # Domain quality advantages
        if len(domain.split('.')[0]) <= 6:
            advantages.append(("premium_length", "Ultra-short premium domain"))
        
        if base_score.brand_score >= 80:
            advantages.append(("brandability", "Exceptional brand potential"))
            
        if base_score.market_score >= 80:
            advantages.append(("market_demand", "High market demand"))
            
        # Future advantages
        if crystal.breakthrough_probability > 0.8:
            advantages.append(("future_trend", "Positioned for breakthrough trend"))
            
        if crystal.viral_coefficient > 2:
            advantages.append(("viral_potential", "High viral spread potential"))
            
        # Return strongest advantage
        if advantages:
            return max(advantages, key=lambda x: {
                "premium_length": 100,
                "brandability": 90,
                "future_trend": 85,
                "market_demand": 80,
                "viral_potential": 75
            }.get(x[0], 50))[1]
            
        return "Standard market opportunity"
    
    def _calculate_moat_strength(self,
                               base_score,
                               crystal: CrystalBallPrediction,
                               disruption: DisruptionPrediction) -> float:
        """Calculate defensive moat strength (0-100)"""
        
        moat_score = 0
        
        # Brand moat
        if base_score.brand_score >= 80:
            moat_score += 30
        elif base_score.brand_score >= 60:
            moat_score += 20
        else:
            moat_score += 10
            
        # Market position moat
        if crystal.breakthrough_probability > 0.7:
            moat_score += 25
        elif crystal.breakthrough_probability > 0.5:
            moat_score += 15
        else:
            moat_score += 5
            
        # Disruption protection
        if disruption.probability < 0.3:
            moat_score += 20  # Low disruption risk
        elif disruption.probability < 0.5:
            moat_score += 10
            
        # Network effects
        if crystal.viral_coefficient > 1.5:
            moat_score += 15
        elif crystal.viral_coefficient > 1:
            moat_score += 10
        else:
            moat_score += 5
            
        # Domain quality
        if ".com" in base_score.domain:
            moat_score += 10
            
        return min(100, moat_score)
    
    def _generate_immediate_actions(self,
                                  base_score,
                                  crystal: CrystalBallPrediction,
                                  viral: ViralCascadePrediction,
                                  vc: VCMovementPrediction) -> List[str]:
        """Generate immediate action items"""
        
        actions = []
        
        # Critical actions based on scores
        if base_score.overall_score >= 85 and crystal.breakthrough_probability > 0.8:
            actions.append("🚨 IMMEDIATE: Register domain within next hour")
            actions.append("🔒 Enable maximum privacy protection")
            actions.append("💎 Do NOT list publicly - this is a premium hold")
            
        elif base_score.overall_score >= 70:
            actions.append("✅ Register domain within 24 hours")
            actions.append("📝 Create holding page with 'Coming Soon'")
            actions.append("📊 Set up traffic monitoring")
            
        # Viral preparation
        if viral.viral_probability > 0.7:
            actions.append(f"📱 Reserve social handles on {', '.join(viral.platform_sequence[:3])}")
            actions.append(f"👥 Prepare for influencer outreach (>{viral.influencer_threshold:,} followers)")
            
        # VC preparation
        if vc.investment_heat_score > 70:
            actions.append("💼 Create pitch deck template for potential buyers")
            actions.append("📈 Document all development/traffic metrics")
            
        # Market timing
        if crystal.investment_window[0] <= datetime.now() <= crystal.investment_window[1]:
            actions.append("⏰ You are in the optimal investment window - act now")
            
        return actions[:5]  # Top 5 actions
    
    def _generate_monitoring_triggers(self,
                                    crystal: CrystalBallPrediction,
                                    viral: ViralCascadePrediction,
                                    disruption: DisruptionPrediction) -> List[Dict]:
        """Generate monitoring triggers"""
        
        triggers = []
        
        # Price triggers
        triggers.append({
            "type": "price_alert",
            "condition": f"domain_value > ${crystal.peak_value_prediction * 0.8:,.0f}",
            "action": "Consider selling - approaching peak value",
            "priority": "high"
        })
        
        # Viral triggers
        if viral.cascade_triggers:
            triggers.append({
                "type": "viral_cascade",
                "condition": viral.cascade_triggers[0],
                "action": "Prepare for traffic surge and inquiries",
                "priority": "high"
            })
            
        # Market triggers
        for event, date in crystal.inflection_points[:2]:
            triggers.append({
                "type": "market_inflection",
                "condition": f"date >= {date.strftime('%Y-%m-%d')}",
                "action": f"Market inflection point: {event}",
                "priority": "medium"
            })
            
        # Disruption triggers
        if disruption.early_warning_signals:
            triggers.append({
                "type": "disruption_warning",
                "condition": disruption.early_warning_signals[0],
                "action": "Review position - market disruption approaching",
                "priority": "high"
            })
            
        return triggers
    
    def _generate_exit_strategies(self,
                                crystal: CrystalBallPrediction,
                                vc: VCMovementPrediction,
                                optimal_holding: int) -> List[Dict]:
        """Generate exit strategy options"""
        
        strategies = []
        
        # Peak value exit
        strategies.append({
            "strategy": "peak_value_exit",
            "timeline": f"{crystal.time_to_mainstream} days",
            "target_price": crystal.peak_value_prediction,
            "probability": crystal.breakthrough_probability,
            "description": "Sell at predicted peak value"
        })
        
        # Early bird exit
        early_exit_price = crystal.peak_value_prediction * 0.7
        early_exit_days = int(crystal.time_to_mainstream * 0.5)
        strategies.append({
            "strategy": "early_bird_exit",
            "timeline": f"{early_exit_days} days",
            "target_price": early_exit_price,
            "probability": min(0.9, crystal.breakthrough_probability * 1.2),
            "description": "Take profits early with higher certainty"
        })
        
        # VC exit
        if vc.exit_potential > 0.6:
            strategies.append({
                "strategy": "strategic_acquisition",
                "timeline": f"{vc.time_to_liquidity} months",
                "target_price": crystal.peak_value_prediction * 1.5,
                "probability": vc.exit_potential,
                "description": "Hold for strategic buyer or portfolio acquisition"
            })
            
        # Hold forever
        if crystal.market_cap_potential > 10:  # $10B+ market
            strategies.append({
                "strategy": "diamond_hands",
                "timeline": "5+ years",
                "target_price": crystal.peak_value_prediction * 10,
                "probability": crystal.breakthrough_probability * 0.5,
                "description": "Hold for massive long-term appreciation"
            })
            
        return sorted(strategies, key=lambda x: x['probability'], reverse=True)


async def demonstrate_advanced_scoring():
    """Demonstrate advanced scoring capabilities"""
    
    # Create sample domain
    domain = "quantumai.com"
    
    # Create engine
    engine = AdvancedScoringEngine()
    
    # Score with crystal ball
    logger.info("🔮 Activating advanced AI scoring engine...")
    
    advanced_score = await engine.score_with_crystal_ball(domain)
    
    # Display results
    print("\n" + "="*80)
    print("🔮 ADVANCED AI DOMAIN SCORE REPORT 🔮")
    print("="*80)
    print(f"\nDomain: {advanced_score.domain}")
    print(f"Overall Score: {advanced_score.overall_score:.1f}/100")
    print(f"Investment Grade: {advanced_score.investment_grade}")
    print(f"AI Confidence: {advanced_score.ai_confidence_score:.1%}")
    
    print("\n📊 CRYSTAL BALL PREDICTIONS:")
    print(f"  • Breakthrough Probability: {advanced_score.breakthrough_probability:.1%}")
    print(f"  • Time to Mainstream: {advanced_score.time_to_mainstream} days")
    print(f"  • Peak Value: ${advanced_score.peak_value_prediction:,.0f}")
    print(f"  • Market Cap Potential: ${advanced_score.market_cap_potential:.1f}B")
    
    print("\n🦠 VIRAL CASCADE ANALYSIS:")
    print(f"  • Viral Probability: {advanced_score.viral_probability:.1%}")
    print(f"  • Cascade Velocity: {advanced_score.cascade_velocity:.0f} adoptions/day")
    print(f"  • Influencer Threshold: {advanced_score.influencer_threshold:,} followers")
    
    print("\n💰 VC MARKET INTELLIGENCE:")
    print(f"  • VC Heat Score: {advanced_score.vc_heat_score:.1f}/100")
    print(f"  • Predicted Funding Rounds: {advanced_score.predicted_funding_rounds}")
    print(f"  • Exit Potential: {advanced_score.exit_potential:.1%}")
    
    print("\n🌊 DISRUPTION DETECTION:")
    print(f"  • Disruption Probability: {advanced_score.disruption_probability:.1%}")
    print(f"  • Disruption Type: {advanced_score.disruption_type}")
    print(f"  • Affected Industries: {', '.join(advanced_score.affected_industries[:3])}")
    
    print("\n📈 INVESTMENT METRICS:")
    print(f"  • Risk-Adjusted Return: {advanced_score.risk_adjusted_return:.1f}")
    print(f"  • Optimal Holding Period: {advanced_score.optimal_holding_period} months")
    print(f"  • Market Timing Score: {advanced_score.market_timing_score:.1f}/100")
    
    print("\n🛡️ STRATEGIC POSITION:")
    print(f"  • Competitive Advantage: {advanced_score.competitive_advantage}")
    print(f"  • Moat Strength: {advanced_score.moat_strength:.1f}/100")
    
    print("\n🎯 IMMEDIATE ACTIONS:")
    for i, action in enumerate(advanced_score.immediate_actions, 1):
        print(f"  {i}. {action}")
    
    print("\n⚡ MONITORING TRIGGERS:")
    for trigger in advanced_score.monitoring_triggers[:3]:
        print(f"  • {trigger['type']}: {trigger['condition']}")
        print(f"    → {trigger['action']}")
    
    print("\n🚪 EXIT STRATEGIES:")
    for strategy in advanced_score.exit_strategies[:3]:
        print(f"  • {strategy['strategy']} ({strategy['probability']:.1%} success)")
        print(f"    Timeline: {strategy['timeline']}, Target: ${strategy['target_price']:,.0f}")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    asyncio.run(demonstrate_advanced_scoring())