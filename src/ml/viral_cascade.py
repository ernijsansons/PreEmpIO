"""Viral Cascade Predictor - Predict viral spreading patterns before they happen"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import networkx as nx
from scipy.integrate import odeint
from scipy.optimize import curve_fit
import asyncio
from loguru import logger
import json


@dataclass
class ViralCascadePrediction:
    """Prediction of viral cascade behavior"""
    trend: str
    viral_probability: float  # Probability of going viral
    cascade_velocity: float  # Speed of spread (nodes/day)
    peak_reach: int  # Maximum number of people reached
    time_to_peak: int  # Days until peak virality
    cascade_pattern: str  # Type of cascade (explosive, gradual, multi-wave)
    influencer_threshold: int  # Followers needed to trigger cascade
    platform_sequence: List[str]  # Order of platform adoption
    cascade_triggers: List[str]  # Events that will trigger virality
    resistance_factors: List[str]  # What could stop the cascade
    network_effects: Dict[str, float]  # Platform-specific amplification


class NetworkDiffusionModel:
    """Model viral spread through social networks"""
    
    def __init__(self):
        self.networks = {
            'twitter': self._create_twitter_network(),
            'tiktok': self._create_tiktok_network(),
            'reddit': self._create_reddit_network(),
            'linkedin': self._create_linkedin_network(),
        }
        
    def _create_twitter_network(self) -> nx.Graph:
        """Create Twitter-like network topology"""
        # Power-law distribution with high clustering
        G = nx.powerlaw_cluster_graph(1000, 5, 0.3)
        
        # Add influencer nodes
        for i in range(10):
            G.add_node(f'influencer_{i}', 
                      followers=np.random.randint(100000, 1000000),
                      influence_score=np.random.uniform(0.8, 1.0))
        
        # Connect influencers to many nodes
        for inf in [f'influencer_{i}' for i in range(10)]:
            targets = np.random.choice(list(G.nodes()), 100, replace=False)
            for target in targets:
                if target != inf:
                    G.add_edge(inf, target)
        
        return G
    
    def _create_tiktok_network(self) -> nx.Graph:
        """Create TikTok-like network (algorithm-driven)"""
        # More random, algorithm-based connections
        G = nx.watts_strogatz_graph(1000, 20, 0.6)
        
        # Add viral potential to nodes
        for node in G.nodes():
            G.nodes[node]['viral_score'] = np.random.beta(2, 5)  # Most low, few high
            
        return G
    
    def _create_reddit_network(self) -> nx.Graph:
        """Create Reddit-like network (community-based)"""
        # Community structure
        communities = []
        for i in range(10):
            # Each subreddit is a dense community
            community = nx.complete_graph(100)
            communities.append(community)
        
        # Combine communities with weak links
        G = nx.union_all(communities)
        
        # Add cross-community connections
        nodes = list(G.nodes())
        for _ in range(200):
            u, v = np.random.choice(nodes, 2, replace=False)
            G.add_edge(u, v)
            
        return G
    
    def _create_linkedin_network(self) -> nx.Graph:
        """Create LinkedIn-like network (professional)"""
        # Small-world professional network
        G = nx.newman_watts_strogatz_graph(1000, 10, 0.1)
        
        # Add professional attributes
        industries = ['tech', 'finance', 'healthcare', 'education', 'marketing']
        for node in G.nodes():
            G.nodes[node]['industry'] = np.random.choice(industries)
            G.nodes[node]['seniority'] = np.random.choice(['junior', 'mid', 'senior', 'executive'])
            
        return G
    
    def simulate_cascade(self, 
                        network_name: str,
                        initial_adopters: int,
                        adoption_probability: float,
                        time_steps: int = 100) -> np.ndarray:
        """Simulate cascade through network"""
        
        G = self.networks[network_name]
        
        # Initialize adoption status
        adopted = set()
        adoption_timeline = []
        
        # Select initial adopters
        initial_nodes = np.random.choice(list(G.nodes()), initial_adopters, replace=False)
        adopted.update(initial_nodes)
        adoption_timeline.append(len(adopted))
        
        # Simulate cascade
        for t in range(time_steps):
            new_adopters = set()
            
            # Check each non-adopted node
            for node in G.nodes():
                if node not in adopted:
                    # Count adopted neighbors
                    neighbors = list(G.neighbors(node))
                    adopted_neighbors = sum(1 for n in neighbors if n in adopted)
                    
                    if neighbors:
                        # Threshold model with randomness
                        adoption_threshold = adopted_neighbors / len(neighbors)
                        
                        # Adjust for influencers
                        if any('influencer' in str(n) for n in neighbors if n in adopted):
                            adoption_threshold *= 2
                        
                        # Random adoption based on threshold
                        if np.random.random() < adoption_probability * adoption_threshold:
                            new_adopters.add(node)
            
            adopted.update(new_adopters)
            adoption_timeline.append(len(adopted))
            
            # Stop if no new adoptions
            if not new_adopters:
                break
                
        return np.array(adoption_timeline)


class SIRModel:
    """Susceptible-Infected-Recovered model for viral dynamics"""
    
    def __init__(self, population: int = 1000000):
        self.N = population  # Total population
        
    def viral_dynamics(self, y, t, beta, gamma, alpha):
        """
        SIR model with viral boost
        beta: transmission rate
        gamma: recovery rate  
        alpha: viral amplification factor
        """
        S, I, R = y
        
        # Viral amplification increases transmission
        viral_factor = 1 + alpha * I / self.N
        
        dSdt = -beta * viral_factor * S * I / self.N
        dIdt = beta * viral_factor * S * I / self.N - gamma * I
        dRdt = gamma * I
        
        return dSdt, dIdt, dRdt
    
    def predict_cascade(self, 
                       initial_infected: int,
                       transmission_rate: float,
                       recovery_rate: float,
                       viral_factor: float,
                       days: int = 100) -> Dict[str, np.ndarray]:
        """Predict viral cascade using SIR model"""
        
        # Initial conditions
        S0 = self.N - initial_infected
        I0 = initial_infected
        R0 = 0
        y0 = [S0, I0, R0]
        
        # Time points
        t = np.linspace(0, days, days)
        
        # Solve ODE
        solution = odeint(self.viral_dynamics, y0, t, 
                         args=(transmission_rate, recovery_rate, viral_factor))
        
        S, I, R = solution.T
        
        return {
            'susceptible': S,
            'infected': I,
            'recovered': R,
            'total_reached': self.N - S,
            'peak_infected': I.max(),
            'time_to_peak': t[I.argmax()]
        }


class MemeDynamics:
    """Model meme propagation dynamics"""
    
    def __init__(self):
        self.meme_lifecycle = {
            'birth': 0.1,      # Creation phase
            'growth': 0.3,     # Rapid spread
            'peak': 0.5,       # Maximum virality
            'decline': 0.7,    # Saturation
            'death': 0.9       # Forgotten
        }
        
    def predict_meme_evolution(self, 
                              meme_quality: float,
                              platform_fit: Dict[str, float],
                              cultural_relevance: float) -> Dict:
        """Predict how a meme/trend will evolve"""
        
        # Viral potential score
        viral_score = (
            meme_quality * 0.4 +
            np.mean(list(platform_fit.values())) * 0.3 +
            cultural_relevance * 0.3
        )
        
        # Predict lifecycle timing
        if viral_score > 0.8:
            # Super viral - fast burn
            lifecycle_days = {
                'birth': 1,
                'growth': 3,
                'peak': 7,
                'decline': 14,
                'death': 30
            }
        elif viral_score > 0.6:
            # Moderate viral - normal cycle
            lifecycle_days = {
                'birth': 3,
                'growth': 7,
                'peak': 21,
                'decline': 45,
                'death': 90
            }
        else:
            # Slow burn or fail
            lifecycle_days = {
                'birth': 7,
                'growth': 30,
                'peak': 60,
                'decline': 120,
                'death': 365
            }
        
        # Platform adoption order
        platform_order = sorted(platform_fit.items(), 
                              key=lambda x: x[1], reverse=True)
        
        return {
            'viral_score': viral_score,
            'lifecycle_days': lifecycle_days,
            'platform_sequence': [p[0] for p in platform_order],
            'mutation_probability': min(0.9, viral_score * 1.2),  # Likely to spawn variants
            'crossover_potential': viral_score * cultural_relevance  # Cross-cultural spread
        }


class InfluencerCascadeModel:
    """Model cascades triggered by influencers"""
    
    def __init__(self):
        self.influencer_tiers = {
            'nano': (1000, 10000),
            'micro': (10000, 100000),
            'mid': (100000, 1000000),
            'macro': (1000000, 10000000),
            'mega': (10000000, float('inf'))
        }
        
    def calculate_cascade_probability(self,
                                    influencer_followers: int,
                                    engagement_rate: float,
                                    content_quality: float,
                                    trend_fit: float) -> float:
        """Calculate probability of triggering cascade"""
        
        # Base probability from follower count
        if influencer_followers > 10000000:
            base_prob = 0.8
        elif influencer_followers > 1000000:
            base_prob = 0.6
        elif influencer_followers > 100000:
            base_prob = 0.4
        elif influencer_followers > 10000:
            base_prob = 0.2
        else:
            base_prob = 0.1
        
        # Adjust for engagement (more important than followers)
        engagement_factor = min(2.0, engagement_rate / 0.02)  # 2% is good engagement
        
        # Final probability
        cascade_prob = base_prob * engagement_factor * content_quality * trend_fit
        
        return min(1.0, cascade_prob)
    
    def predict_cascade_reach(self,
                            initial_followers: int,
                            cascade_probability: float,
                            network_density: float) -> int:
        """Predict total reach of cascade"""
        
        if cascade_probability < 0.3:
            # Won't cascade
            return initial_followers
        
        # Exponential growth model
        growth_factor = cascade_probability * network_density * 10
        
        # Add network effects
        if initial_followers > 1000000:
            growth_factor *= 2  # Mega influencers get platform boost
        
        total_reach = initial_followers * growth_factor
        
        # Add randomness
        total_reach *= np.random.uniform(0.7, 1.3)
        
        return int(total_reach)


class PlatformCascadePredictor:
    """Predict cascades across different platforms"""
    
    def __init__(self):
        self.platform_characteristics = {
            'twitter': {
                'speed': 0.9,        # Very fast
                'reach': 0.7,        # Good reach
                'persistence': 0.3,  # Short-lived
                'algorithm_boost': 0.6
            },
            'tiktok': {
                'speed': 1.0,        # Fastest
                'reach': 0.9,        # Massive reach
                'persistence': 0.2,  # Very short-lived
                'algorithm_boost': 0.95  # Heavy algorithm influence
            },
            'instagram': {
                'speed': 0.6,
                'reach': 0.8,
                'persistence': 0.5,
                'algorithm_boost': 0.7
            },
            'youtube': {
                'speed': 0.4,        # Slower
                'reach': 0.9,        # Great reach
                'persistence': 0.9,  # Long-lasting
                'algorithm_boost': 0.8
            },
            'reddit': {
                'speed': 0.7,
                'reach': 0.6,
                'persistence': 0.7,
                'algorithm_boost': 0.4  # More organic
            },
            'linkedin': {
                'speed': 0.3,        # Slowest
                'reach': 0.5,        # Professional audience
                'persistence': 0.8,  # Long-lasting
                'algorithm_boost': 0.5
            }
        }
        
    def predict_platform_cascade(self,
                               content_type: str,
                               trend: str) -> Dict[str, Dict]:
        """Predict cascade behavior on each platform"""
        
        predictions = {}
        
        # Content type affinities
        content_affinities = {
            'video': {'tiktok': 1.0, 'youtube': 0.9, 'instagram': 0.7},
            'image': {'instagram': 1.0, 'twitter': 0.6, 'reddit': 0.7},
            'text': {'twitter': 1.0, 'reddit': 0.9, 'linkedin': 0.8},
            'meme': {'twitter': 0.9, 'reddit': 1.0, 'tiktok': 0.8},
            'news': {'twitter': 1.0, 'reddit': 0.8, 'linkedin': 0.7},
            'tutorial': {'youtube': 1.0, 'tiktok': 0.6, 'instagram': 0.5}
        }
        
        base_affinity = content_affinities.get(content_type, {})
        
        for platform, chars in self.platform_characteristics.items():
            # Calculate platform-specific cascade metrics
            affinity = base_affinity.get(platform, 0.5)
            
            # Cascade velocity (posts/hour at peak)
            velocity = chars['speed'] * chars['algorithm_boost'] * affinity * 1000
            
            # Total reach potential
            reach = chars['reach'] * affinity * 1000000
            
            # Duration of cascade (hours)
            duration = (1 - chars['speed']) * chars['persistence'] * 168  # Max 1 week
            
            # Time to peak (hours)
            time_to_peak = duration * 0.3 / chars['speed']
            
            predictions[platform] = {
                'cascade_probability': affinity * chars['algorithm_boost'],
                'velocity': velocity,
                'peak_reach': reach,
                'duration_hours': duration,
                'time_to_peak_hours': time_to_peak,
                'algorithm_amplification': chars['algorithm_boost'],
                'optimal_posting_time': self._get_optimal_time(platform),
                'hashtags_needed': self._get_hashtag_strategy(platform, trend)
            }
            
        return predictions
    
    def _get_optimal_time(self, platform: str) -> str:
        """Get optimal posting time for platform"""
        optimal_times = {
            'twitter': "9-10 AM EST weekdays",
            'tiktok': "6-10 AM & 7-11 PM EST",
            'instagram': "11 AM - 1 PM EST",
            'youtube': "2-4 PM EST weekends",
            'reddit': "7-9 AM EST weekdays",
            'linkedin': "7-8 AM & 5-6 PM EST weekdays"
        }
        return optimal_times.get(platform, "Peak activity hours")
    
    def _get_hashtag_strategy(self, platform: str, trend: str) -> List[str]:
        """Generate hashtag strategy"""
        base_tags = [f"#{trend}", f"#{trend}2024", f"#future{trend}"]
        
        platform_specific = {
            'twitter': base_tags + ["#TechTwitter", "#Innovation"],
            'tiktok': base_tags + [f"#{trend}tok", "#fyp", "#viral"],
            'instagram': base_tags + [f"#{trend}gram", "#instagood", "#trending"],
            'linkedin': base_tags + [f"#{trend}industry", "#innovation", "#futureofwork"]
        }
        
        return platform_specific.get(platform, base_tags)[:5]


class ViralCascadeEngine:
    """Main engine for viral cascade prediction"""
    
    def __init__(self):
        self.network_model = NetworkDiffusionModel()
        self.sir_model = SIRModel()
        self.meme_dynamics = MemeDynamics()
        self.influencer_model = InfluencerCascadeModel()
        self.platform_predictor = PlatformCascadePredictor()
        
    async def predict_viral_cascade(self,
                                  trend: str,
                                  initial_data: Dict,
                                  content_type: str = 'mixed') -> ViralCascadePrediction:
        """Make comprehensive viral cascade prediction"""
        
        # 1. Calculate base viral probability
        viral_prob = self._calculate_viral_probability(trend, initial_data)
        
        # 2. Network diffusion simulation
        cascade_patterns = {}
        for network in ['twitter', 'tiktok', 'reddit']:
            cascade = self.network_model.simulate_cascade(
                network,
                initial_adopters=10,
                adoption_probability=viral_prob,
                time_steps=100
            )
            cascade_patterns[network] = cascade
        
        # 3. SIR model prediction
        sir_prediction = self.sir_model.predict_cascade(
            initial_infected=100,
            transmission_rate=viral_prob * 2,
            recovery_rate=0.1,
            viral_factor=viral_prob,
            days=90
        )
        
        # 4. Meme dynamics
        meme_prediction = self.meme_dynamics.predict_meme_evolution(
            meme_quality=initial_data.get('content_quality', 0.7),
            platform_fit={'twitter': 0.8, 'tiktok': 0.9, 'reddit': 0.7},
            cultural_relevance=initial_data.get('cultural_relevance', 0.6)
        )
        
        # 5. Influencer cascade potential
        influencer_threshold = self._calculate_influencer_threshold(viral_prob)
        
        # 6. Platform-specific predictions
        platform_cascades = self.platform_predictor.predict_platform_cascade(
            content_type, trend
        )
        
        # 7. Identify cascade pattern
        pattern = self._identify_cascade_pattern(cascade_patterns, sir_prediction)
        
        # 8. Calculate cascade velocity
        velocity = self._calculate_cascade_velocity(cascade_patterns)
        
        # 9. Identify triggers and resistance
        triggers = self._identify_triggers(trend, initial_data)
        resistance = self._identify_resistance(trend, initial_data)
        
        # 10. Network effects
        network_effects = {
            platform: data['algorithm_amplification'] 
            for platform, data in platform_cascades.items()
        }
        
        return ViralCascadePrediction(
            trend=trend,
            viral_probability=viral_prob,
            cascade_velocity=velocity,
            peak_reach=int(sir_prediction['peak_infected']),
            time_to_peak=int(sir_prediction['time_to_peak']),
            cascade_pattern=pattern,
            influencer_threshold=influencer_threshold,
            platform_sequence=meme_prediction['platform_sequence'],
            cascade_triggers=triggers,
            resistance_factors=resistance,
            network_effects=network_effects
        )
    
    def _calculate_viral_probability(self, trend: str, data: Dict) -> float:
        """Calculate base viral probability"""
        
        factors = {
            'novelty': data.get('novelty_score', 0.5),
            'emotional_impact': data.get('emotional_score', 0.5),
            'shareability': data.get('share_score', 0.6),
            'timing': data.get('timing_score', 0.5),
            'simplicity': data.get('simplicity_score', 0.7),
            'controversy': data.get('controversy_score', 0.3)
        }
        
        # Weight factors
        weights = {
            'novelty': 0.25,
            'emotional_impact': 0.25,
            'shareability': 0.2,
            'timing': 0.15,
            'simplicity': 0.1,
            'controversy': 0.05
        }
        
        viral_prob = sum(factors[k] * weights[k] for k in factors)
        
        # Trend-specific boosts
        if any(hot in trend.lower() for hot in ['ai', 'crypto', 'quantum']):
            viral_prob *= 1.2
            
        return min(1.0, viral_prob)
    
    def _identify_cascade_pattern(self, 
                                cascades: Dict[str, np.ndarray],
                                sir: Dict) -> str:
        """Identify the type of cascade pattern"""
        
        # Analyze growth curves
        twitter_cascade = cascades.get('twitter', np.array([]))
        
        if len(twitter_cascade) > 10:
            # Calculate acceleration
            velocity = np.gradient(twitter_cascade)
            acceleration = np.gradient(velocity)
            
            # Explosive: High initial acceleration
            if acceleration[:10].mean() > acceleration[10:].mean() * 2:
                return "explosive"
            
            # Multi-wave: Multiple peaks
            from scipy.signal import find_peaks
            peaks, _ = find_peaks(velocity, distance=10)
            if len(peaks) > 1:
                return "multi-wave"
            
            # Gradual: Steady growth
            if np.std(velocity) < np.mean(velocity) * 0.3:
                return "gradual"
        
        return "standard"
    
    def _calculate_cascade_velocity(self, cascades: Dict[str, np.ndarray]) -> float:
        """Calculate average cascade velocity"""
        
        velocities = []
        for platform, cascade in cascades.items():
            if len(cascade) > 1:
                # Max daily growth rate
                daily_growth = np.diff(cascade)
                max_velocity = daily_growth.max()
                velocities.append(max_velocity)
        
        return np.mean(velocities) if velocities else 100
    
    def _calculate_influencer_threshold(self, viral_prob: float) -> int:
        """Calculate minimum influencer size to trigger cascade"""
        
        if viral_prob > 0.8:
            return 10000  # Even small influencers can trigger
        elif viral_prob > 0.6:
            return 50000
        elif viral_prob > 0.4:
            return 100000
        else:
            return 500000  # Needs major influencer
    
    def _identify_triggers(self, trend: str, data: Dict) -> List[str]:
        """Identify potential cascade triggers"""
        
        triggers = []
        
        # News triggers
        if data.get('news_correlation', 0) > 0.7:
            triggers.append("Major news coverage or breaking event")
        
        # Celebrity triggers
        if data.get('celebrity_interest', 0) > 0.5:
            triggers.append("Celebrity endorsement or mention")
        
        # Platform triggers
        if data.get('algorithm_friendly', True):
            triggers.append("Platform algorithm promotion")
        
        # Event triggers
        if any(event in trend.lower() for event in ['olympics', 'worldcup', 'election']):
            triggers.append("Major world event correlation")
        
        # Meme triggers
        if data.get('meme_potential', 0) > 0.7:
            triggers.append("Meme-ification by internet culture")
        
        # Technical triggers
        if 'launch' in trend.lower() or 'release' in trend.lower():
            triggers.append("Product launch or major announcement")
        
        return triggers[:4]
    
    def _identify_resistance(self, trend: str, data: Dict) -> List[str]:
        """Identify cascade resistance factors"""
        
        resistance = []
        
        # Complexity resistance
        if data.get('complexity_score', 0) > 0.7:
            resistance.append("Too complex for mass understanding")
        
        # Cultural resistance
        if data.get('cultural_fit', 1.0) < 0.5:
            resistance.append("Cultural barriers or regional limitations")
        
        # Competition resistance
        if data.get('competitor_strength', 0) > 0.7:
            resistance.append("Strong competing trends or narratives")
        
        # Platform resistance
        if data.get('platform_restrictions', False):
            resistance.append("Platform policies or shadowbanning")
        
        # Negative sentiment
        if data.get('sentiment_score', 0.5) < 0.3:
            resistance.append("Negative sentiment or backlash")
        
        # Saturation
        if data.get('market_saturation', 0) > 0.8:
            resistance.append("Market saturation or trend fatigue")
        
        return resistance[:4]


# Demonstration function
async def demonstrate_viral_cascade():
    """Demonstrate viral cascade prediction"""
    
    # Sample data
    initial_data = {
        'novelty_score': 0.85,
        'emotional_score': 0.75,
        'share_score': 0.9,
        'timing_score': 0.8,
        'simplicity_score': 0.7,
        'controversy_score': 0.3,
        'content_quality': 0.85,
        'cultural_relevance': 0.8,
        'news_correlation': 0.6,
        'celebrity_interest': 0.4,
        'algorithm_friendly': True,
        'meme_potential': 0.8,
        'complexity_score': 0.3,
        'competitor_strength': 0.4
    }
    
    # Create engine
    engine = ViralCascadeEngine()
    
    # Make prediction
    logger.info("🦠 Analyzing viral cascade potential...")
    
    prediction = await engine.predict_viral_cascade(
        "quantum-computing",
        initial_data,
        content_type="video"
    )
    
    # Display results
    print("\n" + "="*80)
    print("🦠 VIRAL CASCADE PREDICTION 🦠")
    print("="*80)
    print(f"\nTrend: {prediction.trend}")
    print(f"Viral Probability: {prediction.viral_probability:.1%}")
    print(f"Cascade Pattern: {prediction.cascade_pattern}")
    print(f"Cascade Velocity: {prediction.cascade_velocity:.0f} adoptions/day")
    print(f"Peak Reach: {prediction.peak_reach:,} people")
    print(f"Time to Peak: {prediction.time_to_peak} days")
    print(f"Influencer Threshold: {prediction.influencer_threshold:,} followers")
    
    print(f"\nPlatform Sequence:")
    for i, platform in enumerate(prediction.platform_sequence[:5], 1):
        print(f"  {i}. {platform}")
    
    print(f"\nCascade Triggers:")
    for trigger in prediction.cascade_triggers:
        print(f"  🎯 {trigger}")
    
    print(f"\nResistance Factors:")
    for resistance in prediction.resistance_factors:
        print(f"  🛡️ {resistance}")
    
    print(f"\nNetwork Effects:")
    for platform, effect in sorted(prediction.network_effects.items(), 
                                 key=lambda x: x[1], reverse=True)[:3]:
        print(f"  {platform}: {effect:.1%} algorithm boost")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    asyncio.run(demonstrate_viral_cascade())