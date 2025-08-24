"""Main scoring engine that orchestrates all scoring components"""

from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
from loguru import logger

from ..availability.engine import AvailabilityReport
from ..trends.base import TrendPrediction
from .features import FeatureExtractor
from .ml_models import DomainValuePredictor, ROIPredictor, ComparablesFinder
from .models import (
    DomainScore,
    InvestmentRecommendation,
    MarketTrend,
    PortfolioAnalysis,
    PricePoint
)


class ScoringEngine:
    """Advanced domain scoring engine with ML predictions"""
    
    def __init__(self):
        self.feature_extractor = FeatureExtractor()
        self.value_predictor = DomainValuePredictor()
        self.roi_predictor = ROIPredictor()
        self.comparables_finder = ComparablesFinder()
        
        # Investment grade thresholds
        self.grade_thresholds = {
            "AAA": 90,
            "AA": 80,
            "A": 70,
            "BBB": 60,
            "BB": 50,
            "B": 40,
            "CCC": 30
        }
    
    def score_domain(self,
                    domain: str,
                    availability: Optional[AvailabilityReport] = None,
                    trend: Optional[TrendPrediction] = None) -> DomainScore:
        """
        Score a single domain with comprehensive analysis
        
        Args:
            domain: Domain name to score
            availability: Availability report if available
            trend: Trend prediction if available
            
        Returns:
            Complete domain score with predictions
        """
        # Extract features
        features = self.feature_extractor.extract(domain)
        
        # Predict value
        predicted_value, confidence_interval = self.value_predictor.predict(features)
        
        # Calculate ROI
        roi, time_to_profit = self.roi_predictor.predict_roi(
            predicted_value,
            features,
            holding_months=18
        )
        
        # Find comparables
        comparables = self.comparables_finder.find_comparables(features, domain)
        
        # Calculate component scores
        market_score = self._calculate_market_score(features, trend, comparables)
        brand_score = self._calculate_brand_score(features)
        technical_score = self._calculate_technical_score(features, availability)
        risk_score = self._calculate_risk_score(features, availability, trend)
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(
            market_score,
            brand_score,
            technical_score,
            risk_score
        )
        
        # Determine investment grade
        investment_grade = self._determine_grade(overall_score)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            domain,
            overall_score,
            features,
            availability,
            trend
        )
        
        # Find similar domains
        similar_domains = self._find_similar_domains(domain, comparables)
        
        return DomainScore(
            domain=domain,
            overall_score=overall_score,
            investment_grade=investment_grade,
            market_score=market_score,
            brand_score=brand_score,
            technical_score=technical_score,
            risk_score=risk_score,
            predicted_value=predicted_value,
            confidence_interval=confidence_interval,
            roi_projection=roi,
            time_to_profit=time_to_profit,
            trademark_risk=self._assess_trademark_risk(domain),
            market_saturation=self._assess_market_saturation(features, trend),
            technical_issues=self._identify_technical_issues(features),
            recommended_actions=recommendations,
            similar_domains=similar_domains
        )
    
    def score_batch(self,
                   domains: List[str],
                   availability_reports: Optional[Dict[str, AvailabilityReport]] = None,
                   trends: Optional[Dict[str, TrendPrediction]] = None) -> List[DomainScore]:
        """Score multiple domains efficiently"""
        scores = []
        
        for domain in domains:
            try:
                availability = availability_reports.get(domain) if availability_reports else None
                trend = None
                
                # Find matching trend
                if trends:
                    # Extract base name for trend matching
                    base_name = domain.split('.')[0]
                    for term, trend_pred in trends.items():
                        if term in base_name.lower():
                            trend = trend_pred
                            break
                
                score = self.score_domain(domain, availability, trend)
                scores.append(score)
                
            except Exception as e:
                logger.error(f"Failed to score {domain}: {e}")
                # Create minimal score
                scores.append(DomainScore(
                    domain=domain,
                    overall_score=0,
                    investment_grade="CCC",
                    market_score=0,
                    brand_score=0,
                    technical_score=0,
                    risk_score=100,
                    predicted_value=0,
                    confidence_interval=(0, 0),
                    roi_projection=0,
                    time_to_profit=999,
                    trademark_risk=1.0,
                    market_saturation=1.0
                ))
        
        return scores
    
    def analyze_portfolio(self, domain_scores: List[DomainScore]) -> PortfolioAnalysis:
        """Analyze a portfolio of domains"""
        if not domain_scores:
            return PortfolioAnalysis(
                total_domains=0,
                total_value=0,
                total_cost=0,
                average_score=0,
                risk_score=0,
                diversification_score=0,
                liquidity_score=0,
                current_roi=0,
                projected_annual_return=0,
                sharpe_ratio=0,
                grade_distribution={},
                tld_distribution={},
                industry_distribution={}
            )
        
        # Calculate totals
        total_domains = len(domain_scores)
        total_value = sum(score.predicted_value for score in domain_scores)
        total_cost = total_value * 0.1  # Assume 10% of value as cost
        
        # Calculate averages
        average_score = np.mean([score.overall_score for score in domain_scores])
        average_risk = np.mean([score.risk_score for score in domain_scores])
        
        # Calculate diversification
        diversification_score = self._calculate_diversification(domain_scores)
        
        # Calculate liquidity (based on score distribution)
        liquidity_score = self._calculate_liquidity(domain_scores)
        
        # Calculate returns
        current_roi = ((total_value - total_cost) / total_cost) * 100
        projected_returns = [score.roi_projection for score in domain_scores]
        projected_annual_return = np.mean(projected_returns)
        
        # Calculate Sharpe ratio (simplified)
        returns_std = np.std(projected_returns)
        risk_free_rate = 3  # 3% annual
        sharpe_ratio = (projected_annual_return - risk_free_rate) / (returns_std + 1e-6)
        
        # Grade distribution
        grade_distribution = {}
        for score in domain_scores:
            grade = score.investment_grade
            grade_distribution[grade] = grade_distribution.get(grade, 0) + 1
        
        # TLD distribution
        tld_distribution = {}
        for score in domain_scores:
            tld = "." + score.domain.split(".")[-1] if "." in score.domain else ".com"
            tld_distribution[tld] = tld_distribution.get(tld, 0) + 1
        
        # Industry distribution (simplified)
        industry_distribution = self._analyze_industries(domain_scores)
        
        # Generate recommendations
        rebalancing = self._generate_rebalancing_suggestions(
            domain_scores,
            grade_distribution,
            tld_distribution
        )
        
        sell_candidates = [
            score.domain for score in domain_scores
            if score.overall_score < 40 or score.risk_score > 70
        ]
        
        return PortfolioAnalysis(
            total_domains=total_domains,
            total_value=total_value,
            total_cost=total_cost,
            average_score=average_score,
            risk_score=average_risk,
            diversification_score=diversification_score,
            liquidity_score=liquidity_score,
            current_roi=current_roi,
            projected_annual_return=projected_annual_return,
            sharpe_ratio=sharpe_ratio,
            grade_distribution=grade_distribution,
            tld_distribution=tld_distribution,
            industry_distribution=industry_distribution,
            rebalancing_suggestions=rebalancing,
            sell_candidates=sell_candidates[:10]  # Top 10
        )
    
    def generate_investment_recommendation(self,
                                         domain_score: DomainScore,
                                         budget: float = 10000) -> InvestmentRecommendation:
        """Generate detailed investment recommendation"""
        # Determine action based on score
        if domain_score.overall_score >= 85:
            action = "strong_buy"
            confidence = 0.9
        elif domain_score.overall_score >= 70:
            action = "buy"
            confidence = 0.7
        elif domain_score.overall_score >= 50:
            action = "hold"
            confidence = 0.5
        elif domain_score.overall_score >= 35:
            action = "sell"
            confidence = 0.6
        else:
            action = "strong_sell"
            confidence = 0.8
        
        # Primary factors
        primary_factors = []
        if domain_score.brand_score >= 80:
            primary_factors.append("Exceptional brandability")
        if domain_score.market_score >= 80:
            primary_factors.append("Strong market demand")
        if domain_score.predicted_value > 10000:
            primary_factors.append(f"High value potential (${domain_score.predicted_value:,.0f})")
        
        # Risk factors
        risk_factors = []
        if domain_score.trademark_risk > 0.5:
            risk_factors.append("Potential trademark conflicts")
        if domain_score.market_saturation > 0.7:
            risk_factors.append("Market may be saturated")
        if domain_score.risk_score > 60:
            risk_factors.append("Above average risk profile")
        
        # Opportunity factors
        opportunity_factors = []
        if domain_score.roi_projection > 200:
            opportunity_factors.append(f"Exceptional ROI potential ({domain_score.roi_projection:.0f}%)")
        if domain_score.time_to_profit <= 6:
            opportunity_factors.append(f"Quick profit turnaround ({domain_score.time_to_profit} months)")
        
        # Calculate targets
        entry_target = domain_score.predicted_value * 0.8  # Buy at 20% discount
        exit_target = domain_score.predicted_value * 1.5   # Sell at 50% premium
        stop_loss = domain_score.predicted_value * 0.5     # Stop at 50% loss
        
        # Portfolio weight (based on score and budget)
        max_weight = min(0.2, budget * 0.1 / domain_score.predicted_value)
        weight_recommendation = max_weight * (domain_score.overall_score / 100)
        
        # Immediate actions
        immediate_actions = []
        if action in ["strong_buy", "buy"]:
            immediate_actions.append(f"Register domain immediately (est. ${entry_target:.2f})")
            immediate_actions.append("Set up landing page with contact info")
            immediate_actions.append("List on major marketplaces")
        
        # Monitoring triggers
        triggers = [
            {"event": "price_increase", "threshold": exit_target, "action": "consider_selling"},
            {"event": "price_decrease", "threshold": stop_loss, "action": "evaluate_exit"},
            {"event": "trademark_filed", "domain_pattern": domain_score.domain.split('.')[0], "action": "legal_review"}
        ]
        
        return InvestmentRecommendation(
            action=action,
            confidence=confidence,
            primary_factors=primary_factors,
            risk_factors=risk_factors,
            opportunity_factors=opportunity_factors,
            optimal_holding_period=domain_score.time_to_profit + 6,  # Add buffer
            entry_price_target=entry_target,
            exit_price_target=exit_target,
            stop_loss_price=stop_loss,
            portfolio_weight_recommendation=weight_recommendation,
            correlation_with_portfolio=0.3,  # Default moderate correlation
            immediate_actions=immediate_actions,
            monitoring_triggers=triggers
        )
    
    def _calculate_market_score(self,
                              features,
                              trend: Optional[TrendPrediction],
                              comparables: List) -> float:
        """Calculate market demand score"""
        score = 50  # Base score
        
        # Similar sales influence
        if comparables:
            avg_price = np.mean([c.sale_price for c in comparables[:3]])
            if avg_price > 10000:
                score += 20
            elif avg_price > 5000:
                score += 15
            elif avg_price > 1000:
                score += 10
            else:
                score += 5
        
        # Search volume influence
        if features.search_volume:
            if features.search_volume > 5000:
                score += 15
            elif features.search_volume > 1000:
                score += 10
            elif features.search_volume > 100:
                score += 5
        
        # Trend influence
        if trend:
            if trend.predicted_momentum > 0.8:
                score += 15
            elif trend.predicted_momentum > 0.6:
                score += 10
            elif trend.predicted_momentum > 0.4:
                score += 5
        
        # Industry alignment
        score += features.industry_alignment * 10
        
        return min(100, score)
    
    def _calculate_brand_score(self, features) -> float:
        """Calculate brandability score"""
        score = 0
        
        # Core brandability
        score += features.brandability_index * 40
        
        # Memorability
        score += features.memorability_score * 20
        
        # Pronounceability
        score += features.pronounceability_score * 15
        
        # Length bonus
        if features.length <= 6:
            score += 15
        elif features.length <= 8:
            score += 10
        elif features.length <= 10:
            score += 5
        
        # No numbers/hyphens bonus
        if not features.has_numbers and not features.has_hyphens:
            score += 10
        
        return min(100, score)
    
    def _calculate_technical_score(self,
                                 features,
                                 availability: Optional[AvailabilityReport]) -> float:
        """Calculate technical quality score"""
        score = 50
        
        # SEO friendliness
        score += features.seo_friendliness * 20
        
        # Typability
        score += features.typability_score * 15
        
        # TLD premium
        score += features.tld_premium_score * 15
        
        # Availability bonus
        if availability:
            if availability.has_premium_domains:
                score += 10
            if availability.has_key_social:
                score += 10
            
            # Penalize if .com is taken
            if ".com" in availability.domains and not availability.domains[".com"].available:
                score -= 20
        
        return max(0, min(100, score))
    
    def _calculate_risk_score(self,
                            features,
                            availability: Optional[AvailabilityReport],
                            trend: Optional[TrendPrediction]) -> float:
        """Calculate risk score (lower is better)"""
        risk = 0
        
        # Trademark risk
        tm_risk = self._assess_trademark_risk(features.keyword_relevance)
        risk += tm_risk * 30
        
        # Market saturation
        if trend and trend.current_momentum > 0.8:
            risk += 20  # Late to the trend
        
        # Technical risks
        if features.has_numbers:
            risk += 10
        if features.has_hyphens:
            risk += 10
        if features.phonetic_complexity > 0.7:
            risk += 15
        
        # Availability risks
        if availability and not availability.has_key_social:
            risk += 15
        
        # Length risk
        if features.length > 12:
            risk += 10
        elif features.length > 15:
            risk += 20
        
        return min(100, risk)
    
    def _calculate_overall_score(self,
                               market: float,
                               brand: float,
                               technical: float,
                               risk: float) -> float:
        """Calculate weighted overall score"""
        # Weights
        weights = {
            "market": 0.35,
            "brand": 0.30,
            "technical": 0.20,
            "risk": 0.15
        }
        
        # Risk is inverted (lower is better)
        risk_score = 100 - risk
        
        overall = (
            market * weights["market"] +
            brand * weights["brand"] +
            technical * weights["technical"] +
            risk_score * weights["risk"]
        )
        
        return overall
    
    def _determine_grade(self, score: float) -> str:
        """Determine investment grade"""
        for grade, threshold in self.grade_thresholds.items():
            if score >= threshold:
                return grade
        return "D"
    
    def _assess_trademark_risk(self, keyword_relevance: float) -> float:
        """Assess trademark risk"""
        # Simplified - in production would check actual TM database
        if keyword_relevance > 0.8:
            return 0.7  # High risk for very relevant keywords
        elif keyword_relevance > 0.6:
            return 0.4
        else:
            return 0.2
    
    def _assess_market_saturation(self,
                                features,
                                trend: Optional[TrendPrediction]) -> float:
        """Assess market saturation"""
        saturation = 0.3  # Base
        
        # Trend-based saturation
        if trend:
            if trend.current_momentum > 0.8:
                saturation += 0.4
            elif trend.current_momentum > 0.6:
                saturation += 0.2
        
        # Keyword saturation
        if features.keyword_relevance > 0.8:
            saturation += 0.2
        
        return min(1.0, saturation)
    
    def _identify_technical_issues(self, features) -> List[str]:
        """Identify technical issues"""
        issues = []
        
        if features.length > 15:
            issues.append("Domain name too long")
        if features.has_hyphens:
            issues.append("Contains hyphens (reduces value)")
        if features.has_numbers:
            issues.append("Contains numbers (reduces memorability)")
        if features.pronounceability_score < 0.4:
            issues.append("Difficult to pronounce")
        if features.typability_score < 0.4:
            issues.append("Difficult to type")
        
        return issues
    
    def _generate_recommendations(self,
                                domain: str,
                                score: float,
                                features,
                                availability: Optional[AvailabilityReport],
                                trend: Optional[TrendPrediction]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Score-based recommendations
        if score >= 85:
            recommendations.append("🔥 IMMEDIATE ACTION: Register this premium domain now!")
            recommendations.append("💎 Set minimum sale price at 10x registration cost")
        elif score >= 70:
            recommendations.append("✅ Strong candidate - register within 24 hours")
            recommendations.append("📈 List on premium marketplaces after registration")
        elif score >= 50:
            recommendations.append("👍 Moderate opportunity - consider if budget allows")
            recommendations.append("🔍 Research comparable sales before investing")
        else:
            recommendations.append("⚠️ High risk - only invest if you have insider knowledge")
        
        # Availability recommendations
        if availability:
            if availability.has_premium_domains and availability.has_key_social:
                recommendations.append("🌟 Excellent availability - secure all platforms")
            elif not availability.has_key_social:
                recommendations.append("📱 Limited social availability - consider alternatives")
        
        # Trend recommendations
        if trend:
            if trend.growth_potential > 0.5:
                recommendations.append(f"📊 High growth potential ({trend.growth_potential:.0%})")
            if trend.predicted_momentum > 0.8:
                recommendations.append("🚀 Trending topic - act fast before saturation")
        
        # Feature-based recommendations
        if features.length <= 6 and not features.has_numbers:
            recommendations.append("💰 Premium short domain - hold for maximum value")
        
        return recommendations
    
    def _find_similar_domains(self,
                            domain: str,
                            comparables: List) -> List[Dict[str, any]]:
        """Find similar domains that sold"""
        similar = []
        
        for comp in comparables[:5]:
            similar.append({
                "domain": comp.domain,
                "sale_price": comp.sale_price,
                "days_ago": comp.days_ago,
                "similarity": comp.similarity_score
            })
        
        return similar
    
    def _calculate_diversification(self, scores: List[DomainScore]) -> float:
        """Calculate portfolio diversification score"""
        if len(scores) < 2:
            return 0.0
        
        # TLD diversity
        tlds = set()
        for score in scores:
            tld = "." + score.domain.split(".")[-1] if "." in score.domain else ".com"
            tlds.add(tld)
        
        tld_diversity = len(tlds) / len(scores)
        
        # Score diversity (standard deviation)
        score_values = [s.overall_score for s in scores]
        score_std = np.std(score_values)
        score_diversity = min(1.0, score_std / 30)  # Normalize to 0-1
        
        # Length diversity
        lengths = [len(s.domain.split(".")[0]) for s in scores]
        length_diversity = len(set(lengths)) / len(scores)
        
        # Combined diversity
        diversity = (tld_diversity + score_diversity + length_diversity) / 3
        
        return diversity
    
    def _calculate_liquidity(self, scores: List[DomainScore]) -> float:
        """Calculate portfolio liquidity score"""
        # High-score domains are more liquid
        high_quality = sum(1 for s in scores if s.overall_score >= 70)
        liquidity = high_quality / len(scores)
        
        # Premium TLDs are more liquid
        premium_tlds = [".com", ".ai", ".io", ".net"]
        premium_count = sum(
            1 for s in scores
            if any(s.domain.endswith(tld) for tld in premium_tlds)
        )
        
        tld_liquidity = premium_count / len(scores)
        
        return (liquidity + tld_liquidity) / 2
    
    def _analyze_industries(self, scores: List[DomainScore]) -> Dict[str, int]:
        """Analyze industry distribution"""
        industries = {
            "tech": 0,
            "finance": 0,
            "health": 0,
            "ecommerce": 0,
            "general": 0
        }
        
        tech_keywords = ["tech", "app", "software", "ai", "cloud", "data"]
        finance_keywords = ["pay", "coin", "money", "invest", "trade"]
        health_keywords = ["health", "med", "care", "fit", "bio"]
        ecommerce_keywords = ["shop", "buy", "store", "market"]
        
        for score in scores:
            name = score.domain.lower()
            
            if any(kw in name for kw in tech_keywords):
                industries["tech"] += 1
            elif any(kw in name for kw in finance_keywords):
                industries["finance"] += 1
            elif any(kw in name for kw in health_keywords):
                industries["health"] += 1
            elif any(kw in name for kw in ecommerce_keywords):
                industries["ecommerce"] += 1
            else:
                industries["general"] += 1
        
        return industries
    
    def _generate_rebalancing_suggestions(self,
                                        scores: List[DomainScore],
                                        grade_dist: Dict[str, int],
                                        tld_dist: Dict[str, int]) -> List[Dict[str, any]]:
        """Generate portfolio rebalancing suggestions"""
        suggestions = []
        
        # Check grade concentration
        total = len(scores)
        for grade, count in grade_dist.items():
            if count / total > 0.4:  # More than 40% in one grade
                if grade in ["AAA", "AA", "A"]:
                    suggestions.append({
                        "action": "diversify_down",
                        "reason": f"Too concentrated in {grade} grade ({count}/{total})",
                        "recommendation": "Add some B/BB grade domains for balance"
                    })
                else:
                    suggestions.append({
                        "action": "upgrade_quality",
                        "reason": f"Too many low-grade domains ({grade}: {count}/{total})",
                        "recommendation": "Sell low performers and invest in A-grade domains"
                    })
        
        # Check TLD concentration
        for tld, count in tld_dist.items():
            if count / total > 0.5:  # More than 50% in one TLD
                suggestions.append({
                    "action": "diversify_tld",
                    "reason": f"Over-concentrated in {tld} ({count}/{total})",
                    "recommendation": f"Diversify into other premium TLDs"
                })
        
        # Check overall quality
        avg_score = np.mean([s.overall_score for s in scores])
        if avg_score < 50:
            suggestions.append({
                "action": "quality_improvement",
                "reason": f"Low average portfolio score ({avg_score:.1f})",
                "recommendation": "Focus on acquiring higher quality domains"
            })
        
        return suggestions