"""Venture Capital Movement Tracker - Predict where smart money is going"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from collections import defaultdict
import networkx as nx
from loguru import logger
import asyncio
import json


@dataclass
class VCMovementPrediction:
    """Prediction of VC movement and investment trends"""
    sector: str
    investment_heat_score: float  # 0-100 how hot the sector is
    predicted_funding_rounds: int  # Next 6 months
    average_round_size: float  # In millions
    top_investors: List[str]  # Most likely to invest
    emerging_subsectors: List[str]  # Specific niches getting attention
    exit_potential: float  # Likelihood of successful exits
    time_to_liquidity: int  # Months to typical exit
    geographical_hotspots: List[str]  # Where investments concentrate
    founder_profiles: Dict[str, float]  # What VCs look for
    competitive_landscape: Dict[str, float]  # Competition for deals
    investment_thesis: str  # Why VCs are interested


@dataclass
class VCFirm:
    """Model of a VC firm's behavior"""
    name: str
    aum: float  # Assets under management in millions
    focus_sectors: List[str]
    stage_preference: List[str]  # seed, series_a, etc.
    check_size_range: Tuple[float, float]  # Min and max in millions
    portfolio_companies: int
    recent_investments: List[Dict]
    investment_pace: float  # Deals per month
    risk_appetite: float  # 0-1
    follow_on_rate: float  # Percentage that get follow-on
    exit_track_record: float  # Success rate


class VCNetworkAnalyzer:
    """Analyze VC co-investment networks and syndicate patterns"""
    
    def __init__(self):
        self.vc_network = nx.Graph()
        self.sector_networks = defaultdict(nx.Graph)
        self._build_vc_ecosystem()
        
    def _build_vc_ecosystem(self):
        """Build the VC ecosystem network"""
        # Top tier VCs
        tier1_vcs = [
            "Sequoia Capital", "Andreessen Horowitz", "Accel",
            "Benchmark", "Greylock Partners", "Kleiner Perkins",
            "GV", "Founders Fund", "Lightspeed", "NEA"
        ]
        
        # Add nodes with attributes
        for vc in tier1_vcs:
            self.vc_network.add_node(vc, tier=1, influence=0.9)
        
        # Tier 2 VCs
        tier2_vcs = [
            "General Catalyst", "Bessemer", "Index Ventures",
            "Insight Partners", "Tiger Global", "Coatue",
            "Redpoint", "Menlo Ventures", "Sapphire Ventures"
        ]
        
        for vc in tier2_vcs:
            self.vc_network.add_node(vc, tier=2, influence=0.7)
        
        # Create co-investment relationships
        # Tier 1 VCs often co-invest
        for i, vc1 in enumerate(tier1_vcs):
            for vc2 in tier1_vcs[i+1:]:
                if np.random.random() > 0.5:  # 50% chance of relationship
                    weight = np.random.uniform(0.5, 1.0)
                    self.vc_network.add_edge(vc1, vc2, weight=weight)
        
        # Cross-tier relationships
        for vc1 in tier1_vcs:
            for vc2 in tier2_vcs:
                if np.random.random() > 0.7:  # 30% chance
                    weight = np.random.uniform(0.3, 0.7)
                    self.vc_network.add_edge(vc1, vc2, weight=weight)
    
    def analyze_syndicate_patterns(self, lead_investor: str) -> Dict[str, float]:
        """Predict likely co-investors based on lead"""
        co_investors = {}
        
        if lead_investor in self.vc_network:
            # Get connected VCs
            neighbors = self.vc_network.neighbors(lead_investor)
            
            for neighbor in neighbors:
                # Weight by connection strength and influence
                edge_weight = self.vc_network[lead_investor][neighbor]['weight']
                node_influence = self.vc_network.nodes[neighbor]['influence']
                
                co_invest_probability = edge_weight * node_influence
                co_investors[neighbor] = co_invest_probability
        
        # Sort by probability
        return dict(sorted(co_investors.items(), 
                          key=lambda x: x[1], reverse=True))
    
    def detect_investment_clusters(self) -> Dict[str, List[str]]:
        """Detect VC investment clusters/syndicates"""
        # Find communities in the network
        communities = nx.community.greedy_modularity_communities(self.vc_network)
        
        clusters = {}
        for i, community in enumerate(communities):
            cluster_name = f"syndicate_{i+1}"
            clusters[cluster_name] = list(community)
            
        return clusters


class InvestmentTrendAnalyzer:
    """Analyze investment trends and patterns"""
    
    def __init__(self):
        self.sector_momentum = {}
        self.stage_distributions = {}
        self.geography_trends = {}
        
    def calculate_sector_momentum(self, 
                                sector: str,
                                recent_deals: List[Dict]) -> float:
        """Calculate momentum score for a sector"""
        
        if not recent_deals:
            return 0.0
        
        # Time decay for deals (recent deals matter more)
        now = datetime.now()
        momentum_score = 0.0
        
        for deal in recent_deals:
            deal_date = deal.get('date', now)
            days_ago = (now - deal_date).days
            
            # Exponential decay with 90-day half-life
            time_weight = np.exp(-days_ago / 90)
            
            # Deal size weight (larger deals = more momentum)
            size_weight = np.log10(deal.get('amount', 1000000) / 1000000 + 1)
            
            # Investor quality weight
            investor_weight = self._get_investor_quality(deal.get('investors', []))
            
            momentum_score += time_weight * size_weight * investor_weight
        
        # Normalize by number of deals
        momentum_score = momentum_score / len(recent_deals) * 10
        
        return min(100, momentum_score)
    
    def _get_investor_quality(self, investors: List[str]) -> float:
        """Score investor quality"""
        tier1_investors = {
            "Sequoia", "a16z", "Accel", "Benchmark", "Greylock",
            "Kleiner Perkins", "Founders Fund", "GV", "NEA"
        }
        
        quality_score = 0.0
        for investor in investors:
            if any(tier1 in investor for tier1 in tier1_investors):
                quality_score += 1.0
            else:
                quality_score += 0.5
                
        return max(1.0, quality_score)
    
    def predict_next_hot_sectors(self, 
                               current_trends: Dict[str, float],
                               market_conditions: Dict) -> List[Tuple[str, float]]:
        """Predict which sectors will heat up next"""
        
        predictions = []
        
        # Sector rotation patterns
        sector_succession = {
            "ai": ["robotics", "quantum", "edge_computing"],
            "crypto": ["defi", "web3_infrastructure", "tokenization"],
            "biotech": ["longevity", "synthetic_biology", "neurotechnology"],
            "climate": ["carbon_capture", "fusion", "geoengineering"],
            "fintech": ["embedded_finance", "defi", "digital_banking"],
            "saas": ["vertical_saas", "ai_saas", "plg_platforms"]
        }
        
        for current_sector, heat in current_trends.items():
            if heat > 70:  # Hot sector
                # Predict next sectors
                next_sectors = sector_succession.get(current_sector, [])
                
                for next_sector in next_sectors:
                    # Base probability from current heat
                    base_prob = heat / 100 * 0.6
                    
                    # Adjust for market conditions
                    if market_conditions.get('risk_appetite', 0.5) > 0.7:
                        base_prob *= 1.2  # More experimental in bull market
                    
                    # Add some randomness
                    final_prob = base_prob * np.random.uniform(0.8, 1.2)
                    
                    predictions.append((next_sector, min(1.0, final_prob)))
        
        # Sort by probability
        predictions.sort(key=lambda x: x[1], reverse=True)
        
        return predictions[:10]


class DealFlowPredictor:
    """Predict deal flow patterns"""
    
    def __init__(self):
        self.seasonal_patterns = {
            'Q1': 1.1,   # Strong start
            'Q2': 1.0,   # Normal
            'Q3': 0.8,   # Summer slowdown
            'Q4': 0.95   # Year-end push
        }
        
        self.stage_multiples = {
            'pre_seed': 0.5,
            'seed': 1.0,
            'series_a': 1.5,
            'series_b': 2.5,
            'series_c': 4.0,
            'growth': 8.0
        }
        
    def predict_funding_rounds(self,
                             sector: str,
                             market_heat: float,
                             timeframe_months: int = 6) -> Dict[str, int]:
        """Predict number of funding rounds by stage"""
        
        # Base predictions
        base_rounds = {
            'pre_seed': 20,
            'seed': 15,
            'series_a': 8,
            'series_b': 4,
            'series_c': 2,
            'growth': 1
        }
        
        # Adjust for sector heat
        heat_multiplier = 0.5 + (market_heat / 100) * 1.5
        
        # Adjust for timeframe
        time_multiplier = timeframe_months / 6
        
        predictions = {}
        for stage, base_count in base_rounds.items():
            # Apply multipliers
            predicted = base_count * heat_multiplier * time_multiplier
            
            # Add randomness
            predicted *= np.random.uniform(0.8, 1.2)
            
            predictions[stage] = int(predicted)
            
        return predictions
    
    def predict_round_sizes(self,
                          sector: str,
                          stage: str,
                          market_conditions: Dict) -> Tuple[float, float]:
        """Predict funding round size range (in millions)"""
        
        # Base ranges by stage (min, max)
        base_ranges = {
            'pre_seed': (0.1, 0.5),
            'seed': (0.5, 3.0),
            'series_a': (3.0, 15.0),
            'series_b': (15.0, 50.0),
            'series_c': (50.0, 150.0),
            'growth': (100.0, 500.0)
        }
        
        min_size, max_size = base_ranges.get(stage, (1.0, 10.0))
        
        # Sector multipliers
        sector_multiples = {
            'ai': 1.5,
            'biotech': 1.3,
            'quantum': 1.4,
            'space': 1.6,
            'fintech': 1.2,
            'saas': 1.0,
            'consumer': 0.8
        }
        
        sector_mult = sector_multiples.get(sector, 1.0)
        
        # Market condition adjustments
        if market_conditions.get('bull_market', False):
            sector_mult *= 1.3
        elif market_conditions.get('bear_market', False):
            sector_mult *= 0.7
            
        return (min_size * sector_mult, max_size * sector_mult)


class FounderProfileAnalyzer:
    """Analyze what VCs look for in founders"""
    
    def __init__(self):
        self.key_attributes = {
            'technical_expertise': 0.25,
            'domain_experience': 0.20,
            'previous_exits': 0.15,
            'top_tier_education': 0.10,
            'strong_network': 0.10,
            'sales_ability': 0.10,
            'vision_clarity': 0.10
        }
        
    def calculate_founder_score(self, founder_profile: Dict) -> float:
        """Calculate how attractive a founder is to VCs"""
        
        score = 0.0
        
        for attribute, weight in self.key_attributes.items():
            if attribute in founder_profile:
                score += founder_profile[attribute] * weight
                
        # Special bonuses
        if founder_profile.get('serial_entrepreneur', False):
            score *= 1.2
            
        if founder_profile.get('technical_cofounder', False):
            score *= 1.1
            
        return min(1.0, score)
    
    def identify_ideal_profiles(self, sector: str) -> Dict[str, float]:
        """Identify ideal founder profiles for a sector"""
        
        sector_profiles = {
            'ai': {
                'phd_ml': 0.9,
                'big_tech_experience': 0.8,
                'research_publications': 0.7,
                'open_source_contributions': 0.6
            },
            'biotech': {
                'phd_biology': 0.9,
                'pharma_experience': 0.8,
                'clinical_trials': 0.7,
                'regulatory_knowledge': 0.8
            },
            'fintech': {
                'finance_background': 0.8,
                'compliance_experience': 0.7,
                'banking_relationships': 0.8,
                'technical_skills': 0.6
            },
            'b2b_saas': {
                'sales_experience': 0.9,
                'product_management': 0.8,
                'customer_success': 0.7,
                'growth_hacking': 0.6
            }
        }
        
        return sector_profiles.get(sector, {
            'strong_execution': 0.8,
            'industry_knowledge': 0.7,
            'leadership_skills': 0.7,
            'fundraising_ability': 0.6
        })


class GeographicalAnalyzer:
    """Analyze geographical investment patterns"""
    
    def __init__(self):
        self.tech_hubs = {
            'silicon_valley': {
                'concentration': 0.35,
                'growth_rate': 1.05,
                'sectors': ['ai', 'saas', 'biotech']
            },
            'new_york': {
                'concentration': 0.15,
                'growth_rate': 1.10,
                'sectors': ['fintech', 'media', 'ecommerce']
            },
            'boston': {
                'concentration': 0.10,
                'growth_rate': 1.08,
                'sectors': ['biotech', 'robotics', 'edtech']
            },
            'austin': {
                'concentration': 0.05,
                'growth_rate': 1.20,
                'sectors': ['enterprise', 'crypto', 'hardware']
            },
            'miami': {
                'concentration': 0.03,
                'growth_rate': 1.25,
                'sectors': ['crypto', 'fintech', 'latin_america']
            }
        }
        
    def predict_emerging_hubs(self) -> List[Tuple[str, float]]:
        """Predict emerging tech hubs"""
        
        emerging_hubs = [
            ('denver', 0.7),      # Lifestyle + tech
            ('seattle', 0.8),     # Big tech spillover
            ('atlanta', 0.6),     # Growing ecosystem
            ('salt_lake', 0.5),   # Low cost + talent
            ('dubai', 0.7),       # Global hub ambitions
            ('singapore', 0.8),   # Asia headquarters
            ('berlin', 0.6),      # European tech capital
            ('bangalore', 0.7),   # Global engineering hub
        ]
        
        return emerging_hubs


class VCMovementTracker:
    """Main VC movement tracking engine"""
    
    def __init__(self):
        self.network_analyzer = VCNetworkAnalyzer()
        self.trend_analyzer = InvestmentTrendAnalyzer()
        self.dealflow_predictor = DealFlowPredictor()
        self.founder_analyzer = FounderProfileAnalyzer()
        self.geo_analyzer = GeographicalAnalyzer()
        
    async def track_vc_movements(self,
                               sector: str,
                               market_data: Dict) -> VCMovementPrediction:
        """Track and predict VC movements for a sector"""
        
        # 1. Calculate investment heat
        recent_deals = market_data.get('recent_deals', [])
        heat_score = self.trend_analyzer.calculate_sector_momentum(
            sector, recent_deals
        )
        
        # 2. Predict funding rounds
        funding_predictions = self.dealflow_predictor.predict_funding_rounds(
            sector, heat_score, timeframe_months=6
        )
        
        total_rounds = sum(funding_predictions.values())
        
        # 3. Predict round sizes
        avg_sizes = []
        for stage in ['seed', 'series_a', 'series_b']:
            min_size, max_size = self.dealflow_predictor.predict_round_sizes(
                sector, stage, market_data
            )
            avg_sizes.append((min_size + max_size) / 2)
        
        avg_round_size = np.mean(avg_sizes)
        
        # 4. Identify top investors
        top_investors = self._identify_top_investors(sector, heat_score)
        
        # 5. Find emerging subsectors
        current_trends = {sector: heat_score}
        emerging = self.trend_analyzer.predict_next_hot_sectors(
            current_trends, market_data
        )
        emerging_subsectors = [s[0] for s in emerging[:5]]
        
        # 6. Calculate exit potential
        exit_potential = self._calculate_exit_potential(
            sector, heat_score, market_data
        )
        
        # 7. Time to liquidity
        time_to_liquidity = self._estimate_time_to_liquidity(sector)
        
        # 8. Geographical hotspots
        geo_hotspots = self._identify_geographical_hotspots(sector)
        
        # 9. Founder profiles
        founder_profiles = self.founder_analyzer.identify_ideal_profiles(sector)
        
        # 10. Competitive landscape
        competitive_landscape = self._analyze_competitive_landscape(
            sector, heat_score
        )
        
        # 11. Generate investment thesis
        thesis = self._generate_investment_thesis(
            sector, heat_score, emerging_subsectors, market_data
        )
        
        return VCMovementPrediction(
            sector=sector,
            investment_heat_score=heat_score,
            predicted_funding_rounds=total_rounds,
            average_round_size=avg_round_size,
            top_investors=top_investors,
            emerging_subsectors=emerging_subsectors,
            exit_potential=exit_potential,
            time_to_liquidity=time_to_liquidity,
            geographical_hotspots=geo_hotspots,
            founder_profiles=founder_profiles,
            competitive_landscape=competitive_landscape,
            investment_thesis=thesis
        )
    
    def _identify_top_investors(self, sector: str, heat_score: float) -> List[str]:
        """Identify most likely investors"""
        
        # Sector-specific investors
        sector_specialists = {
            'ai': ['Andreessen Horowitz', 'GV', 'Amplify Partners'],
            'biotech': ['Arch Venture', 'Flagship Pioneering', 'Third Rock'],
            'fintech': ['Ribbit Capital', 'QED Investors', 'Accel'],
            'crypto': ['Paradigm', 'Polychain', 'a16z crypto'],
            'climate': ['Breakthrough Energy', 'Lowercarbon', 'Energy Impact']
        }
        
        specialists = sector_specialists.get(sector, [])
        
        # Add generalists if hot sector
        if heat_score > 70:
            generalists = ['Sequoia', 'Accel', 'Lightspeed', 'NEA', 'Bessemer']
            specialists.extend(generalists)
            
        return specialists[:10]
    
    def _calculate_exit_potential(self, 
                                sector: str,
                                heat_score: float,
                                market_data: Dict) -> float:
        """Calculate likelihood of successful exits"""
        
        # Base exit rates by sector
        sector_exit_rates = {
            'saas': 0.7,
            'ai': 0.6,
            'biotech': 0.4,
            'hardware': 0.3,
            'consumer': 0.5,
            'fintech': 0.6,
            'crypto': 0.5
        }
        
        base_rate = sector_exit_rates.get(sector, 0.5)
        
        # Adjust for market heat
        heat_multiplier = 0.5 + (heat_score / 100) * 1.0
        
        # Adjust for market conditions
        if market_data.get('ipo_window_open', False):
            heat_multiplier *= 1.3
        
        if market_data.get('ma_activity_high', False):
            heat_multiplier *= 1.2
            
        return min(0.9, base_rate * heat_multiplier)
    
    def _estimate_time_to_liquidity(self, sector: str) -> int:
        """Estimate months to typical exit"""
        
        # Sector-specific timelines
        sector_timelines = {
            'saas': 84,        # 7 years
            'ai': 72,          # 6 years
            'biotech': 120,    # 10 years
            'hardware': 96,    # 8 years
            'consumer': 60,    # 5 years
            'fintech': 72,     # 6 years
            'crypto': 48       # 4 years (faster)
        }
        
        base_timeline = sector_timelines.get(sector, 84)
        
        # Add some variance
        variance = int(base_timeline * 0.2)
        return base_timeline + np.random.randint(-variance, variance)
    
    def _identify_geographical_hotspots(self, sector: str) -> List[str]:
        """Identify geographical hotspots for sector"""
        
        hotspots = []
        
        for hub, data in self.geo_analyzer.tech_hubs.items():
            if sector in data['sectors']:
                hotspots.append(hub)
        
        # Add emerging hubs if high growth sector
        if sector in ['ai', 'crypto', 'climate']:
            emerging = self.geo_analyzer.predict_emerging_hubs()
            hotspots.extend([h[0] for h in emerging[:3]])
            
        return hotspots[:5]
    
    def _analyze_competitive_landscape(self, 
                                     sector: str,
                                     heat_score: float) -> Dict[str, float]:
        """Analyze competitive dynamics"""
        
        landscape = {}
        
        # Deal competition
        if heat_score > 80:
            landscape['deal_competition'] = 0.9  # Very competitive
            landscape['valuation_inflation'] = 0.8  # Prices going up
            landscape['due_diligence_speed'] = 0.9  # Fast decisions
        elif heat_score > 60:
            landscape['deal_competition'] = 0.7
            landscape['valuation_inflation'] = 0.6
            landscape['due_diligence_speed'] = 0.7
        else:
            landscape['deal_competition'] = 0.4
            landscape['valuation_inflation'] = 0.3
            landscape['due_diligence_speed'] = 0.5
            
        # Add sector-specific factors
        if sector in ['ai', 'crypto']:
            landscape['talent_competition'] = 0.9
            landscape['IP_importance'] = 0.8
            
        return landscape
    
    def _generate_investment_thesis(self,
                                  sector: str,
                                  heat_score: float,
                                  emerging_subsectors: List[str],
                                  market_data: Dict) -> str:
        """Generate investment thesis"""
        
        theses = {
            'ai': f"AI transformation is accelerating across industries with {heat_score:.0f}% heat score. Focus on {', '.join(emerging_subsectors[:2])} for maximum alpha.",
            'biotech': f"Biotech entering new golden age with {heat_score:.0f}% momentum. Gene therapy and {emerging_subsectors[0]} showing exceptional promise.",
            'fintech': f"Financial infrastructure rebuild continues with {heat_score:.0f}% VC interest. {emerging_subsectors[0]} represents next frontier.",
            'crypto': f"Web3 infrastructure maturing rapidly at {heat_score:.0f}% heat. {', '.join(emerging_subsectors[:2])} are key investment areas.",
            'climate': f"Climate tech seeing unprecedented {heat_score:.0f}% VC attention. {emerging_subsectors[0]} solutions are investment priorities."
        }
        
        base_thesis = theses.get(sector, 
            f"{sector} showing strong {heat_score:.0f}% momentum with focus on {emerging_subsectors[0]}."
        )
        
        # Add market condition context
        if market_data.get('bull_market', False):
            base_thesis += " Bull market conditions favor aggressive growth investments."
        elif market_data.get('bear_market', False):
            base_thesis += " Bear market creating opportunities for disciplined investors."
            
        return base_thesis


# Demonstration
async def demonstrate_vc_tracker():
    """Demonstrate VC tracking capabilities"""
    
    # Sample market data
    market_data = {
        'recent_deals': [
            {
                'date': datetime.now() - timedelta(days=10),
                'amount': 50000000,
                'investors': ['Sequoia Capital', 'Accel']
            },
            {
                'date': datetime.now() - timedelta(days=30),
                'amount': 25000000,
                'investors': ['Andreessen Horowitz']
            }
        ],
        'bull_market': True,
        'ipo_window_open': True,
        'ma_activity_high': True,
        'risk_appetite': 0.8
    }
    
    # Create tracker
    tracker = VCMovementTracker()
    
    # Track movements
    logger.info("💰 Tracking VC movements...")
    
    prediction = await tracker.track_vc_movements("ai", market_data)
    
    # Display results
    print("\n" + "="*80)
    print("💰 VC MOVEMENT PREDICTION REPORT 💰")
    print("="*80)
    print(f"\nSector: {prediction.sector}")
    print(f"Investment Heat Score: {prediction.investment_heat_score:.1f}/100")
    print(f"Predicted Funding Rounds (6 months): {prediction.predicted_funding_rounds}")
    print(f"Average Round Size: ${prediction.average_round_size:.1f}M")
    print(f"Exit Potential: {prediction.exit_potential:.1%}")
    print(f"Time to Liquidity: {prediction.time_to_liquidity} months")
    
    print(f"\nTop Investors:")
    for investor in prediction.top_investors[:5]:
        print(f"  • {investor}")
    
    print(f"\nEmerging Subsectors:")
    for subsector in prediction.emerging_subsectors[:5]:
        print(f"  📈 {subsector}")
    
    print(f"\nGeographical Hotspots:")
    for location in prediction.geographical_hotspots:
        print(f"  📍 {location}")
    
    print(f"\nIdeal Founder Profiles:")
    for trait, importance in sorted(prediction.founder_profiles.items(), 
                                  key=lambda x: x[1], reverse=True)[:4]:
        print(f"  • {trait}: {importance:.1%} importance")
    
    print(f"\nCompetitive Landscape:")
    for factor, intensity in prediction.competitive_landscape.items():
        print(f"  • {factor}: {intensity:.1%}")
    
    print(f"\n💡 Investment Thesis:")
    print(f"{prediction.investment_thesis}")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    asyncio.run(demonstrate_vc_tracker())