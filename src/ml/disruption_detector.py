"""Market Disruption Detector - Identify paradigm shifts before they happen"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from scipy import stats, signal
from sklearn.ensemble import IsolationForest
from sklearn.cluster import DBSCAN
import networkx as nx
from loguru import logger
import asyncio
import warnings
warnings.filterwarnings('ignore')


@dataclass
class DisruptionPrediction:
    """Prediction of market disruption"""
    disruption_type: str  # technological, business_model, regulatory, social
    probability: float  # 0-1 probability of disruption
    time_horizon: int  # Days until disruption manifests
    impact_magnitude: float  # 0-100 scale of impact
    affected_industries: List[str]
    disruption_vectors: List[str]  # How disruption will spread
    early_warning_signals: List[str]  # What to watch for
    defensive_strategies: List[str]  # How incumbents might respond
    opportunity_areas: List[str]  # Where to invest/build
    key_enablers: List[str]  # Technologies/trends enabling disruption
    tipping_points: List[Tuple[str, datetime]]  # Critical events and dates
    confidence_score: float  # Model confidence in prediction


class ParadigmShiftDetector:
    """Detect fundamental paradigm shifts in markets"""
    
    def __init__(self):
        self.historical_shifts = {
            'internet': {
                'year': 1995,
                'precursors': ['arpanet', 'www', 'mosaic_browser'],
                'early_signals': ['email_adoption', 'web_pages', 'dial_up'],
                'impact': 95
            },
            'mobile': {
                'year': 2007,
                'precursors': ['blackberry', '3g_networks', 'palm_pilot'],
                'early_signals': ['app_stores', 'touch_screens', 'mobile_web'],
                'impact': 90
            },
            'cloud': {
                'year': 2006,
                'precursors': ['virtualization', 'saas', 'broadband'],
                'early_signals': ['aws_launch', 'subscription_software', 'apis'],
                'impact': 85
            },
            'ai': {
                'year': 2022,
                'precursors': ['deep_learning', 'transformers', 'gpu_computing'],
                'early_signals': ['chatgpt', 'midjourney', 'copilot'],
                'impact': 95
            }
        }
        
    def detect_paradigm_shift(self, 
                            signals: Dict[str, float],
                            trend_data: pd.DataFrame) -> Dict[str, float]:
        """Detect if we're approaching a paradigm shift"""
        
        shift_indicators = {
            'exponential_adoption': self._check_exponential_growth(trend_data),
            'cross_industry_impact': self._check_cross_industry(signals),
            'infrastructure_readiness': self._check_infrastructure(signals),
            'cost_curve_collapse': self._check_cost_dynamics(trend_data),
            'network_effects': self._check_network_effects(signals),
            'regulatory_lag': self._check_regulatory_environment(signals),
            'social_acceptance': self._check_social_readiness(signals),
            'competitive_dynamics': self._check_competitive_landscape(signals)
        }
        
        # Calculate overall paradigm shift probability
        weights = {
            'exponential_adoption': 0.2,
            'cross_industry_impact': 0.15,
            'infrastructure_readiness': 0.15,
            'cost_curve_collapse': 0.15,
            'network_effects': 0.1,
            'regulatory_lag': 0.1,
            'social_acceptance': 0.1,
            'competitive_dynamics': 0.05
        }
        
        shift_probability = sum(
            shift_indicators[k] * weights[k] 
            for k in weights
        )
        
        return {
            'probability': shift_probability,
            'indicators': shift_indicators,
            'stage': self._determine_shift_stage(shift_probability),
            'acceleration_factor': self._calculate_acceleration(trend_data)
        }
    
    def _check_exponential_growth(self, data: pd.DataFrame) -> float:
        """Check for exponential growth patterns"""
        if len(data) < 20:
            return 0.0
            
        values = data['value'].values if 'value' in data else data.iloc[:, 0].values
        
        # Fit exponential curve
        try:
            x = np.arange(len(values))
            log_y = np.log(values + 1)
            
            # Linear fit on log scale
            slope, intercept, r_value, _, _ = stats.linregress(x, log_y)
            
            # High R² and steep slope indicate exponential growth
            if r_value**2 > 0.8 and slope > 0.1:
                return min(1.0, r_value**2 * slope * 5)
            
        except:
            pass
            
        return 0.0
    
    def _check_cross_industry(self, signals: Dict[str, float]) -> float:
        """Check if trend affects multiple industries"""
        affected_industries = 0
        
        industry_keywords = {
            'finance': ['fintech', 'banking', 'payments'],
            'healthcare': ['medtech', 'biotech', 'health'],
            'retail': ['ecommerce', 'shopping', 'consumer'],
            'manufacturing': ['industry', 'production', 'supply'],
            'education': ['edtech', 'learning', 'training'],
            'transportation': ['mobility', 'logistics', 'delivery']
        }
        
        for industry, keywords in industry_keywords.items():
            if any(kw in str(signals).lower() for kw in keywords):
                affected_industries += 1
                
        return min(1.0, affected_industries / 3)  # 3+ industries = high impact
    
    def _check_infrastructure(self, signals: Dict[str, float]) -> float:
        """Check if supporting infrastructure is ready"""
        infrastructure_signals = [
            'cloud_adoption', 'api_availability', '5g_coverage',
            'developer_tools', 'open_source', 'standards'
        ]
        
        ready_count = sum(1 for sig in infrastructure_signals 
                         if signals.get(sig, 0) > 0.5)
        
        return ready_count / len(infrastructure_signals)
    
    def _check_cost_dynamics(self, data: pd.DataFrame) -> float:
        """Check if costs are collapsing (key disruption indicator)"""
        if 'cost' not in data.columns or len(data) < 10:
            return 0.0
            
        costs = data['cost'].values
        
        # Calculate cost reduction rate
        cost_reduction = (costs[0] - costs[-1]) / costs[0]
        
        # Exponential cost decline?
        x = np.arange(len(costs))
        log_costs = np.log(costs + 1)
        slope, _, r_value, _, _ = stats.linregress(x, log_costs)
        
        if slope < -0.1 and r_value**2 > 0.7:  # Rapid cost decline
            return min(1.0, abs(slope) * 3)
            
        return max(0, cost_reduction)
    
    def _check_network_effects(self, signals: Dict[str, float]) -> float:
        """Check for network effect indicators"""
        network_indicators = [
            'user_growth', 'platform_adoption', 'ecosystem_size',
            'developer_count', 'integration_count'
        ]
        
        network_score = np.mean([
            signals.get(ind, 0) for ind in network_indicators
        ])
        
        # Metcalfe's law - value proportional to n²
        if network_score > 0.5:
            return min(1.0, network_score ** 2)
            
        return network_score
    
    def _check_regulatory_environment(self, signals: Dict[str, float]) -> float:
        """Check regulatory readiness (or lag)"""
        # Regulatory lag often indicates disruption opportunity
        regulatory_lag = signals.get('regulatory_uncertainty', 0.5)
        regulatory_support = signals.get('regulatory_support', 0.5)
        
        # High lag + low support = disruption opportunity
        return regulatory_lag * (1 - regulatory_support)
    
    def _check_social_readiness(self, signals: Dict[str, float]) -> float:
        """Check social acceptance and readiness"""
        social_indicators = [
            'consumer_interest', 'media_coverage', 'social_sentiment',
            'generational_shift', 'behavior_change'
        ]
        
        return np.mean([signals.get(ind, 0.5) for ind in social_indicators])
    
    def _check_competitive_landscape(self, signals: Dict[str, float]) -> float:
        """Check if incumbents are vulnerable"""
        vulnerability_indicators = [
            'incumbent_inertia', 'startup_activity', 'vc_investment',
            'talent_migration', 'margin_pressure'
        ]
        
        return np.mean([signals.get(ind, 0.5) for ind in vulnerability_indicators])
    
    def _determine_shift_stage(self, probability: float) -> str:
        """Determine which stage of paradigm shift we're in"""
        if probability < 0.3:
            return "pre_emergence"
        elif probability < 0.5:
            return "early_emergence"
        elif probability < 0.7:
            return "take_off"
        elif probability < 0.85:
            return "rapid_growth"
        else:
            return "mainstream_adoption"
    
    def _calculate_acceleration(self, data: pd.DataFrame) -> float:
        """Calculate rate of acceleration"""
        if len(data) < 10:
            return 0.0
            
        values = data['value'].values if 'value' in data else data.iloc[:, 0].values
        
        # Calculate velocity and acceleration
        velocity = np.gradient(values)
        acceleration = np.gradient(velocity)
        
        # Recent acceleration vs historical
        recent_accel = np.mean(acceleration[-5:])
        historical_accel = np.mean(acceleration[:-5])
        
        if historical_accel != 0:
            return recent_accel / historical_accel
        
        return 1.0


class AnomalyDetector:
    """Detect anomalies that signal disruption"""
    
    def __init__(self):
        self.isolation_forest = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        
    def detect_market_anomalies(self, 
                              market_data: pd.DataFrame,
                              lookback_days: int = 90) -> List[Dict]:
        """Detect anomalous patterns in market data"""
        
        anomalies = []
        
        if len(market_data) < lookback_days:
            return anomalies
            
        # Prepare features
        features = self._extract_anomaly_features(market_data)
        
        # Fit and predict
        predictions = self.isolation_forest.fit_predict(features)
        
        # Find anomalies
        anomaly_indices = np.where(predictions == -1)[0]
        
        for idx in anomaly_indices:
            anomaly = {
                'date': market_data.index[idx] if hasattr(market_data, 'index') else idx,
                'severity': self._calculate_anomaly_severity(features[idx]),
                'type': self._classify_anomaly(features[idx]),
                'description': self._describe_anomaly(features[idx], market_data)
            }
            anomalies.append(anomaly)
            
        return anomalies
    
    def _extract_anomaly_features(self, data: pd.DataFrame) -> np.ndarray:
        """Extract features for anomaly detection"""
        features = []
        
        # Price/value features
        if 'value' in data.columns:
            values = data['value'].values
            features.extend([
                np.mean(values),
                np.std(values),
                np.max(values) - np.min(values),
                stats.skew(values),
                stats.kurtosis(values)
            ])
        
        # Volume features
        if 'volume' in data.columns:
            volume = data['volume'].values
            features.extend([
                np.mean(volume),
                np.std(volume),
                np.max(volume) / (np.mean(volume) + 1)
            ])
        
        # Momentum features
        if len(data) > 10:
            momentum = np.gradient(data.iloc[:, 0].values)
            features.extend([
                np.mean(momentum),
                np.std(momentum),
                np.max(momentum) - np.min(momentum)
            ])
            
        return np.array(features).reshape(1, -1)
    
    def _calculate_anomaly_severity(self, features: np.ndarray) -> float:
        """Calculate how severe the anomaly is"""
        # Use isolation path length as severity indicator
        severity = self.isolation_forest.score_samples(features.reshape(1, -1))[0]
        
        # Convert to 0-1 scale (more negative = more severe)
        return min(1.0, abs(severity))
    
    def _classify_anomaly(self, features: np.ndarray) -> str:
        """Classify type of anomaly"""
        # Simple classification based on feature patterns
        if features[1] > features[0] * 2:  # High volatility
            return "volatility_spike"
        elif features[2] > features[0] * 3:  # High range
            return "price_breakout"
        elif features[-1] > features[-3] * 2:  # Momentum surge
            return "momentum_shift"
        else:
            return "structural_break"
    
    def _describe_anomaly(self, features: np.ndarray, data: pd.DataFrame) -> str:
        """Generate description of anomaly"""
        descriptions = {
            'volatility_spike': "Unusual market volatility detected",
            'price_breakout': "Significant price movement breaking historical patterns",
            'momentum_shift': "Sudden change in trend momentum",
            'structural_break': "Fundamental shift in market structure"
        }
        
        anomaly_type = self._classify_anomaly(features)
        return descriptions.get(anomaly_type, "Unknown market anomaly")


class DisruptionNetworkAnalyzer:
    """Analyze how disruptions propagate through industries"""
    
    def __init__(self):
        self.industry_network = self._build_industry_network()
        
    def _build_industry_network(self) -> nx.DiGraph:
        """Build network of industry relationships"""
        G = nx.DiGraph()
        
        # Add industry nodes
        industries = [
            'technology', 'finance', 'healthcare', 'retail', 'manufacturing',
            'transportation', 'energy', 'education', 'media', 'real_estate'
        ]
        
        for industry in industries:
            G.add_node(industry)
        
        # Add edges representing influence/dependency
        influences = [
            ('technology', 'finance', 0.9),      # Fintech
            ('technology', 'healthcare', 0.8),   # Healthtech
            ('technology', 'retail', 0.9),       # E-commerce
            ('technology', 'manufacturing', 0.7), # Industry 4.0
            ('technology', 'transportation', 0.8),# Autonomous vehicles
            ('technology', 'education', 0.7),    # Edtech
            ('technology', 'media', 0.9),        # Digital media
            ('finance', 'real_estate', 0.7),     # Proptech
            ('energy', 'transportation', 0.8),   # EVs
            ('healthcare', 'finance', 0.6),      # Health insurance
        ]
        
        for source, target, weight in influences:
            G.add_edge(source, target, weight=weight)
            
        return G
    
    def predict_disruption_cascade(self,
                                 initial_disruption: str,
                                 disruption_strength: float) -> Dict[str, float]:
        """Predict how disruption cascades through industries"""
        
        cascade_impacts = {initial_disruption: disruption_strength}
        
        # Use PageRank-like algorithm for cascade
        for _ in range(5):  # 5 iterations
            new_impacts = {}
            
            for industry in self.industry_network.nodes():
                if industry == initial_disruption:
                    new_impacts[industry] = disruption_strength
                else:
                    # Calculate impact from neighbors
                    impact = 0
                    for predecessor in self.industry_network.predecessors(industry):
                        if predecessor in cascade_impacts:
                            edge_weight = self.industry_network[predecessor][industry]['weight']
                            impact += cascade_impacts[predecessor] * edge_weight * 0.7
                    
                    new_impacts[industry] = impact
            
            cascade_impacts.update(new_impacts)
        
        return cascade_impacts
    
    def identify_disruption_vectors(self,
                                  disruption_type: str) -> List[str]:
        """Identify how disruption will spread"""
        
        vectors = {
            'technological': [
                'API integration proliferation',
                'Open source adoption',
                'Developer ecosystem growth',
                'Platform network effects',
                'Infrastructure cost collapse'
            ],
            'business_model': [
                'Subscription model adoption',
                'Platform marketplace dynamics',
                'Direct-to-consumer shift',
                'Asset-light operations',
                'Data monetization'
            ],
            'regulatory': [
                'Compliance automation',
                'Cross-border harmonization',
                'Regulatory sandboxes',
                'Self-regulatory frameworks',
                'Decentralized governance'
            ],
            'social': [
                'Generational value shifts',
                'Remote work normalization',
                'Sustainability priorities',
                'Digital native behaviors',
                'Community-driven adoption'
            ]
        }
        
        return vectors.get(disruption_type, ['Unknown vectors'])


class OpportunityIdentifier:
    """Identify opportunities created by disruption"""
    
    def __init__(self):
        self.opportunity_patterns = {
            'picks_and_shovels': self._identify_infrastructure_opportunities,
            'migration_services': self._identify_transition_opportunities,
            'new_platforms': self._identify_platform_opportunities,
            'derivative_markets': self._identify_derivative_opportunities
        }
        
    def identify_opportunities(self,
                             disruption_type: str,
                             affected_industries: List[str]) -> List[str]:
        """Identify investment/business opportunities"""
        
        opportunities = []
        
        for pattern_name, identifier in self.opportunity_patterns.items():
            pattern_opportunities = identifier(disruption_type, affected_industries)
            opportunities.extend(pattern_opportunities)
            
        return opportunities
    
    def _identify_infrastructure_opportunities(self,
                                            disruption_type: str,
                                            industries: List[str]) -> List[str]:
        """Identify infrastructure/tooling opportunities"""
        
        infrastructure_map = {
            'technological': [
                'Developer tools and SDKs',
                'Integration platforms',
                'Security and compliance tools',
                'Analytics and monitoring',
                'Training and certification'
            ],
            'business_model': [
                'Billing and subscription management',
                'Customer success platforms',
                'Marketplace infrastructure',
                'Data analytics tools',
                'Financial planning tools'
            ]
        }
        
        return infrastructure_map.get(disruption_type, [])[:3]
    
    def _identify_transition_opportunities(self,
                                         disruption_type: str,
                                         industries: List[str]) -> List[str]:
        """Identify transition/migration opportunities"""
        
        return [
            f"Legacy {ind} modernization services" for ind in industries[:2]
        ] + [
            'Change management consulting',
            'Training and reskilling platforms'
        ]
    
    def _identify_platform_opportunities(self,
                                       disruption_type: str,
                                       industries: List[str]) -> List[str]:
        """Identify new platform opportunities"""
        
        return [
            f"Next-gen {ind} platform" for ind in industries[:2]
        ] + [
            'Cross-industry integration platform',
            'Data exchange marketplace'
        ]
    
    def _identify_derivative_opportunities(self,
                                         disruption_type: str,
                                         industries: List[str]) -> List[str]:
        """Identify derivative market opportunities"""
        
        return [
            'Risk management solutions',
            'Compliance automation',
            'Market intelligence platforms',
            'Talent marketplace'
        ]


class MarketDisruptionDetector:
    """Main disruption detection engine"""
    
    def __init__(self):
        self.paradigm_detector = ParadigmShiftDetector()
        self.anomaly_detector = AnomalyDetector()
        self.network_analyzer = DisruptionNetworkAnalyzer()
        self.opportunity_identifier = OpportunityIdentifier()
        
    async def detect_disruption(self,
                              market_data: pd.DataFrame,
                              signals: Dict[str, float],
                              trend_name: str) -> DisruptionPrediction:
        """Detect and analyze potential market disruption"""
        
        # 1. Check for paradigm shift
        paradigm_analysis = self.paradigm_detector.detect_paradigm_shift(
            signals, market_data
        )
        
        # 2. Detect anomalies
        anomalies = self.anomaly_detector.detect_market_anomalies(market_data)
        
        # 3. Determine disruption type
        disruption_type = self._classify_disruption(
            paradigm_analysis, anomalies, signals
        )
        
        # 4. Calculate disruption probability
        disruption_prob = self._calculate_disruption_probability(
            paradigm_analysis, anomalies, signals
        )
        
        # 5. Estimate time horizon
        time_horizon = self._estimate_time_horizon(
            paradigm_analysis['stage'], 
            paradigm_analysis['acceleration_factor']
        )
        
        # 6. Calculate impact magnitude
        impact_magnitude = self._calculate_impact(
            disruption_prob,
            paradigm_analysis,
            len(anomalies)
        )
        
        # 7. Identify affected industries
        cascade_impacts = self.network_analyzer.predict_disruption_cascade(
            self._map_trend_to_industry(trend_name),
            impact_magnitude / 100
        )
        
        affected_industries = [
            ind for ind, impact in cascade_impacts.items()
            if impact > 0.3
        ]
        
        # 8. Identify disruption vectors
        disruption_vectors = self.network_analyzer.identify_disruption_vectors(
            disruption_type
        )
        
        # 9. Generate early warning signals
        early_warnings = self._generate_early_warnings(
            disruption_type, paradigm_analysis
        )
        
        # 10. Identify defensive strategies
        defensive_strategies = self._identify_defensive_strategies(
            disruption_type, affected_industries
        )
        
        # 11. Find opportunities
        opportunities = self.opportunity_identifier.identify_opportunities(
            disruption_type, affected_industries
        )
        
        # 12. Identify key enablers
        enablers = self._identify_enablers(disruption_type, signals)
        
        # 13. Calculate tipping points
        tipping_points = self._calculate_tipping_points(
            paradigm_analysis, time_horizon
        )
        
        # 14. Calculate confidence
        confidence = self._calculate_confidence(
            paradigm_analysis, len(anomalies), len(market_data)
        )
        
        return DisruptionPrediction(
            disruption_type=disruption_type,
            probability=disruption_prob,
            time_horizon=time_horizon,
            impact_magnitude=impact_magnitude,
            affected_industries=affected_industries,
            disruption_vectors=disruption_vectors,
            early_warning_signals=early_warnings,
            defensive_strategies=defensive_strategies,
            opportunity_areas=opportunities,
            key_enablers=enablers,
            tipping_points=tipping_points,
            confidence_score=confidence
        )
    
    def _classify_disruption(self,
                           paradigm: Dict,
                           anomalies: List,
                           signals: Dict) -> str:
        """Classify the type of disruption"""
        
        # Check various disruption indicators
        tech_score = signals.get('technology_advancement', 0)
        model_score = signals.get('business_model_innovation', 0)
        regulatory_score = signals.get('regulatory_change', 0)
        social_score = signals.get('social_shift', 0)
        
        scores = {
            'technological': tech_score,
            'business_model': model_score,
            'regulatory': regulatory_score,
            'social': social_score
        }
        
        # Return highest scoring type
        return max(scores.items(), key=lambda x: x[1])[0]
    
    def _calculate_disruption_probability(self,
                                        paradigm: Dict,
                                        anomalies: List,
                                        signals: Dict) -> float:
        """Calculate overall disruption probability"""
        
        # Base from paradigm shift analysis
        base_prob = paradigm['probability']
        
        # Boost for anomalies
        anomaly_boost = min(0.2, len(anomalies) * 0.05)
        
        # Market readiness factors
        readiness = np.mean([
            signals.get('market_readiness', 0.5),
            signals.get('technology_maturity', 0.5),
            signals.get('adoption_rate', 0.5)
        ])
        
        final_prob = base_prob + anomaly_boost
        final_prob *= (0.5 + readiness * 0.5)
        
        return min(1.0, final_prob)
    
    def _estimate_time_horizon(self, stage: str, acceleration: float) -> int:
        """Estimate days until disruption manifests"""
        
        stage_timelines = {
            'pre_emergence': 730,      # 2 years
            'early_emergence': 365,    # 1 year
            'take_off': 180,          # 6 months
            'rapid_growth': 90,       # 3 months
            'mainstream_adoption': 30  # 1 month
        }
        
        base_timeline = stage_timelines.get(stage, 365)
        
        # Adjust for acceleration
        if acceleration > 1.5:
            base_timeline = int(base_timeline * 0.5)
        elif acceleration > 1.2:
            base_timeline = int(base_timeline * 0.7)
            
        return base_timeline
    
    def _calculate_impact(self,
                        probability: float,
                        paradigm: Dict,
                        anomaly_count: int) -> float:
        """Calculate disruption impact magnitude"""
        
        # Base impact from probability
        base_impact = probability * 50
        
        # Paradigm shift multiplier
        if paradigm['stage'] in ['rapid_growth', 'mainstream_adoption']:
            base_impact *= 1.5
            
        # Anomaly multiplier
        if anomaly_count > 3:
            base_impact *= 1.2
            
        # Cross-industry bonus
        if paradigm['indicators'].get('cross_industry_impact', 0) > 0.7:
            base_impact *= 1.3
            
        return min(100, base_impact)
    
    def _map_trend_to_industry(self, trend: str) -> str:
        """Map trend name to primary industry"""
        
        industry_keywords = {
            'technology': ['ai', 'software', 'cloud', 'data'],
            'finance': ['fintech', 'defi', 'payment', 'banking'],
            'healthcare': ['health', 'medical', 'bio', 'pharma'],
            'retail': ['commerce', 'shopping', 'consumer'],
            'energy': ['clean', 'renewable', 'battery', 'solar']
        }
        
        trend_lower = trend.lower()
        
        for industry, keywords in industry_keywords.items():
            if any(kw in trend_lower for kw in keywords):
                return industry
                
        return 'technology'  # Default
    
    def _generate_early_warnings(self,
                               disruption_type: str,
                               paradigm: Dict) -> List[str]:
        """Generate early warning signals to watch"""
        
        warnings = {
            'technological': [
                'Open source adoption acceleration',
                'Developer ecosystem growth',
                'Enterprise pilot programs',
                'Patent filing surge',
                'Technical standard emergence'
            ],
            'business_model': [
                'Pricing model experiments',
                'Customer acquisition cost drops',
                'Incumbent margin pressure',
                'New entrant funding rounds',
                'Distribution channel shifts'
            ],
            'regulatory': [
                'Regulatory sandbox announcements',
                'Lobbying activity increase',
                'Compliance cost discussions',
                'Cross-border precedents',
                'Industry association positions'
            ],
            'social': [
                'Generational adoption patterns',
                'Social media sentiment shifts',
                'Influencer endorsements',
                'Behavioral change indicators',
                'Cultural narrative changes'
            ]
        }
        
        return warnings.get(disruption_type, [])[:5]
    
    def _identify_defensive_strategies(self,
                                     disruption_type: str,
                                     industries: List[str]) -> List[str]:
        """Identify how incumbents might defend"""
        
        strategies = {
            'technological': [
                'Aggressive M&A of startups',
                'Internal innovation labs',
                'Strategic partnerships',
                'Patent warfare',
                'Platform lock-in strategies'
            ],
            'business_model': [
                'Hybrid model adoption',
                'Bundling strategies',
                'Loyalty program enhancement',
                'Vertical integration',
                'Geographic expansion'
            ],
            'regulatory': [
                'Regulatory capture attempts',
                'Compliance moats',
                'Industry standard setting',
                'Political lobbying',
                'Legal challenges'
            ],
            'social': [
                'Brand repositioning',
                'Community building',
                'Influencer partnerships',
                'CSR initiatives',
                'Narrative control'
            ]
        }
        
        return strategies.get(disruption_type, [])[:4]
    
    def _identify_enablers(self,
                         disruption_type: str,
                         signals: Dict) -> List[str]:
        """Identify key enabling factors"""
        
        enablers = []
        
        # Technology enablers
        if signals.get('cloud_maturity', 0) > 0.7:
            enablers.append('Cloud infrastructure maturity')
            
        if signals.get('ai_advancement', 0) > 0.7:
            enablers.append('AI/ML capabilities')
            
        if signals.get('mobile_penetration', 0) > 0.8:
            enablers.append('Mobile ubiquity')
            
        # Market enablers
        if signals.get('venture_funding', 0) > 0.7:
            enablers.append('Abundant venture capital')
            
        if signals.get('talent_availability', 0) > 0.6:
            enablers.append('Technical talent pool')
            
        # Social enablers
        if signals.get('generational_shift', 0) > 0.6:
            enablers.append('Generational change')
            
        return enablers[:5]
    
    def _calculate_tipping_points(self,
                                paradigm: Dict,
                                time_horizon: int) -> List[Tuple[str, datetime]]:
        """Calculate critical tipping points"""
        
        tipping_points = []
        now = datetime.now()
        
        # Stage-based tipping points
        stage = paradigm['stage']
        
        if stage == 'early_emergence':
            tipping_points.append((
                'First mainstream adoption',
                now + timedelta(days=time_horizon * 0.3)
            ))
            
        tipping_points.append((
            'Critical mass reached',
            now + timedelta(days=time_horizon * 0.5)
        ))
        
        tipping_points.append((
            'Incumbent response deadline',
            now + timedelta(days=time_horizon * 0.7)
        ))
        
        tipping_points.append((
            'Market structure crystallization',
            now + timedelta(days=time_horizon)
        ))
        
        return tipping_points
    
    def _calculate_confidence(self,
                            paradigm: Dict,
                            anomaly_count: int,
                            data_points: int) -> float:
        """Calculate model confidence"""
        
        # Base confidence from data quantity
        if data_points < 30:
            base_confidence = 0.3
        elif data_points < 100:
            base_confidence = 0.5
        elif data_points < 365:
            base_confidence = 0.7
        else:
            base_confidence = 0.85
            
        # Adjust for signal strength
        signal_strength = paradigm['probability']
        
        # Adjust for anomalies (more anomalies = less confidence)
        anomaly_penalty = min(0.2, anomaly_count * 0.05)
        
        confidence = base_confidence * signal_strength - anomaly_penalty
        
        return max(0.1, min(0.95, confidence))


# Demonstration
async def demonstrate_disruption_detector():
    """Demonstrate disruption detection"""
    
    # Create sample data
    dates = pd.date_range(end=datetime.now(), periods=100, freq='D')
    
    # Simulate pre-disruption pattern
    values = np.linspace(10, 30, 80)
    # Add exponential growth (disruption signal)
    values = np.append(values, 30 * np.exp(np.linspace(0, 1, 20)))
    
    # Add noise
    values += np.random.normal(0, 2, 100)
    
    market_data = pd.DataFrame({
        'date': dates,
        'value': values,
        'volume': np.random.randint(1000, 10000, 100),
        'cost': 100 / (values + 1)  # Costs dropping as value rises
    })
    
    # Market signals
    signals = {
        'technology_advancement': 0.85,
        'market_readiness': 0.75,
        'infrastructure_ready': 0.8,
        'regulatory_uncertainty': 0.6,
        'venture_funding': 0.9,
        'cross_industry_impact': 0.7,
        'network_effects': 0.8,
        'social_acceptance': 0.65
    }
    
    # Create detector
    detector = MarketDisruptionDetector()
    
    # Detect disruption
    logger.info("🌊 Analyzing market disruption patterns...")
    
    prediction = await detector.detect_disruption(
        market_data,
        signals,
        "ai-automation"
    )
    
    # Display results
    print("\n" + "="*80)
    print("🌊 MARKET DISRUPTION PREDICTION 🌊")
    print("="*80)
    print(f"\nDisruption Type: {prediction.disruption_type}")
    print(f"Probability: {prediction.probability:.1%}")
    print(f"Time Horizon: {prediction.time_horizon} days")
    print(f"Impact Magnitude: {prediction.impact_magnitude:.1f}/100")
    print(f"Confidence Score: {prediction.confidence_score:.1%}")
    
    print(f"\nAffected Industries:")
    for industry in prediction.affected_industries[:5]:
        print(f"  • {industry}")
    
    print(f"\nDisruption Vectors:")
    for vector in prediction.disruption_vectors[:4]:
        print(f"  → {vector}")
    
    print(f"\nEarly Warning Signals:")
    for signal in prediction.early_warning_signals[:4]:
        print(f"  ⚠️  {signal}")
    
    print(f"\nKey Enablers:")
    for enabler in prediction.key_enablers:
        print(f"  ✓ {enabler}")
    
    print(f"\nOpportunity Areas:")
    for opportunity in prediction.opportunity_areas[:5]:
        print(f"  💡 {opportunity}")
    
    print(f"\nCritical Tipping Points:")
    for event, date in prediction.tipping_points[:3]:
        print(f"  📅 {event}: {date.strftime('%Y-%m-%d')}")
    
    print(f"\nDefensive Strategies (for incumbents):")
    for strategy in prediction.defensive_strategies[:3]:
        print(f"  🛡️  {strategy}")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    asyncio.run(demonstrate_disruption_detector())