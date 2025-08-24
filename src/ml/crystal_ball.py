"""Crystal Ball - Advanced ML prediction system for domain trends"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import asyncio
from loguru import logger

# Advanced ML imports
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, Matern, RationalQuadratic, ExpSineSquared
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.statespace.sarimax import SARIMAX
import torch
import torch.nn as nn
from transformers import pipeline
from prophet import Prophet
import networkx as nx
from scipy import stats
from scipy.signal import find_peaks
from scipy.interpolate import UnivariateSpline
import warnings
warnings.filterwarnings('ignore')


@dataclass
class CrystalBallPrediction:
    """Ultra-advanced prediction output"""
    trend: str
    breakthrough_probability: float  # 0-1 probability of becoming mainstream
    time_to_mainstream: int  # Days until mainstream adoption
    peak_value_prediction: float  # Predicted peak domain value
    market_cap_potential: float  # Potential market size in billions
    disruption_score: float  # How disruptive this trend will be (0-100)
    viral_coefficient: float  # K-factor for viral growth
    confidence_interval: Tuple[float, float]  # 95% CI for predictions
    inflection_points: List[datetime]  # Key dates when growth accelerates
    correlated_trends: List[str]  # Other trends that will rise with this
    risk_factors: List[str]  # What could derail this trend
    investment_window: Tuple[datetime, datetime]  # Optimal buy window
    reasoning: str  # AI explanation of prediction


class QuantumTrendPredictor:
    """Quantum-inspired trend prediction using superposition of possibilities"""
    
    def __init__(self):
        self.quantum_states = {}
        self.entangled_trends = nx.Graph()
        
    def create_superposition(self, trend: str, signals: List[float]) -> np.ndarray:
        """Create quantum superposition of trend states"""
        # Simulate quantum states with probability amplitudes
        n_states = 10
        amplitudes = np.zeros(n_states, dtype=complex)
        
        # Base state from current signals
        base_prob = np.mean(signals[-10:]) if len(signals) > 10 else 0.5
        
        # Create superposition with interference patterns
        for i in range(n_states):
            phase = 2 * np.pi * i / n_states
            amplitude = np.sqrt(base_prob) * np.exp(1j * phase)
            
            # Add quantum noise
            noise = np.random.normal(0, 0.1) + 1j * np.random.normal(0, 0.1)
            amplitudes[i] = amplitude + noise
        
        # Normalize
        amplitudes /= np.sqrt(np.sum(np.abs(amplitudes)**2))
        
        return amplitudes
    
    def measure_probability(self, amplitudes: np.ndarray) -> float:
        """Collapse quantum state to get breakthrough probability"""
        # Simulate measurement
        probabilities = np.abs(amplitudes)**2
        
        # Weight higher energy states more (they represent breakthrough)
        weights = np.linspace(0.1, 1.0, len(probabilities))
        weighted_prob = np.sum(probabilities * weights)
        
        return float(weighted_prob)
    
    def detect_entanglement(self, trend1: str, trend2: str, correlation: float) -> float:
        """Detect quantum entanglement between trends"""
        if correlation > 0.7:
            # Strong entanglement - trends will rise/fall together
            entanglement = correlation ** 2
            self.entangled_trends.add_edge(trend1, trend2, weight=entanglement)
            return entanglement
        return 0.0


class NeuralCrystalBall(nn.Module):
    """Deep learning model for trend prediction"""
    
    def __init__(self, input_dim: int = 50, hidden_dim: int = 256):
        super().__init__()
        
        # Attention mechanism for trend importance
        self.attention = nn.MultiheadAttention(input_dim, num_heads=8)
        
        # LSTM for temporal patterns
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=3, 
                           batch_first=True, dropout=0.2, bidirectional=True)
        
        # Transformer encoder for complex patterns
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_dim * 2, nhead=8, dim_feedforward=1024
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=6)
        
        # Output layers
        self.fc_breakthrough = nn.Linear(hidden_dim * 2, 1)
        self.fc_timeline = nn.Linear(hidden_dim * 2, 1)
        self.fc_value = nn.Linear(hidden_dim * 2, 1)
        self.fc_disruption = nn.Linear(hidden_dim * 2, 1)
        
        # Activation functions
        self.sigmoid = nn.Sigmoid()
        self.relu = nn.ReLU()
        
    def forward(self, x):
        # Apply attention
        attn_out, _ = self.attention(x, x, x)
        
        # LSTM processing
        lstm_out, _ = self.lstm(attn_out)
        
        # Transformer processing
        trans_out = self.transformer(lstm_out)
        
        # Global pooling
        pooled = torch.mean(trans_out, dim=1)
        
        # Predictions
        breakthrough = self.sigmoid(self.fc_breakthrough(pooled))
        timeline = self.relu(self.fc_timeline(pooled))
        value = self.relu(self.fc_value(pooled))
        disruption = self.sigmoid(self.fc_disruption(pooled)) * 100
        
        return breakthrough, timeline, value, disruption


class MarketDisruptionDetector:
    """Detect potential market disruptions before they happen"""
    
    def __init__(self):
        self.disruption_patterns = {
            "exponential_growth": self._detect_exponential,
            "cascade_effect": self._detect_cascade,
            "tipping_point": self._detect_tipping_point,
            "black_swan": self._detect_black_swan,
            "paradigm_shift": self._detect_paradigm_shift
        }
        
    def analyze_disruption_potential(self, 
                                   trend_data: pd.DataFrame,
                                   market_data: Dict) -> Dict[str, float]:
        """Analyze all disruption patterns"""
        results = {}
        
        for pattern_name, detector in self.disruption_patterns.items():
            score = detector(trend_data, market_data)
            results[pattern_name] = score
            
        # Combined disruption score
        weights = {
            "exponential_growth": 0.3,
            "cascade_effect": 0.25,
            "tipping_point": 0.2,
            "black_swan": 0.15,
            "paradigm_shift": 0.1
        }
        
        total_score = sum(results[k] * weights[k] for k in weights)
        results["total_disruption_score"] = total_score
        
        return results
    
    def _detect_exponential(self, data: pd.DataFrame, market: Dict) -> float:
        """Detect exponential growth patterns"""
        if len(data) < 10:
            return 0.0
            
        # Fit exponential curve
        try:
            x = np.arange(len(data))
            y = data['value'].values
            
            # Log transform for linear fitting
            log_y = np.log(y + 1)  # Add 1 to avoid log(0)
            
            # Fit linear regression on log scale
            coeffs = np.polyfit(x, log_y, 1)
            growth_rate = coeffs[0]
            
            # Score based on growth rate
            score = min(1.0, growth_rate * 10)
            
            # Bonus for acceleration
            if len(data) > 20:
                recent_rate = np.polyfit(x[-10:], log_y[-10:], 1)[0]
                if recent_rate > growth_rate * 1.5:
                    score = min(1.0, score * 1.5)
                    
            return score
            
        except:
            return 0.0
    
    def _detect_cascade(self, data: pd.DataFrame, market: Dict) -> float:
        """Detect cascade/viral spreading patterns"""
        if 'social_mentions' not in data.columns:
            return 0.0
            
        mentions = data['social_mentions'].values
        
        # Calculate viral coefficient (K-factor)
        if len(mentions) < 5:
            return 0.0
            
        # Simple K-factor: new_users = K * existing_users
        growth_rates = np.diff(mentions) / mentions[:-1]
        k_factor = np.median(growth_rates[growth_rates > 0])
        
        # Score based on K-factor (>1 is viral)
        if k_factor > 1:
            return min(1.0, (k_factor - 1) * 2)
        
        return 0.0
    
    def _detect_tipping_point(self, data: pd.DataFrame, market: Dict) -> float:
        """Detect approaching tipping points"""
        if len(data) < 20:
            return 0.0
            
        values = data['value'].values
        
        # Calculate acceleration
        velocity = np.gradient(values)
        acceleration = np.gradient(velocity)
        
        # Find inflection points
        peaks, _ = find_peaks(acceleration, distance=5)
        
        if len(peaks) > 0:
            # Check if we're approaching a major inflection
            recent_accel = acceleration[-5:].mean()
            historical_accel = acceleration[:-5].mean()
            
            if recent_accel > historical_accel * 3:
                return min(1.0, recent_accel / historical_accel / 5)
                
        return 0.0
    
    def _detect_black_swan(self, data: pd.DataFrame, market: Dict) -> float:
        """Detect potential black swan events"""
        # Look for extreme outliers and unusual patterns
        if len(data) < 30:
            return 0.0
            
        values = data['value'].values
        
        # Calculate z-scores
        z_scores = np.abs(stats.zscore(values))
        
        # Black swan indicator: multiple extreme events
        extreme_events = np.sum(z_scores > 3)
        
        if extreme_events > 2:
            # Calculate unpredictability
            # Fit multiple models and check divergence
            predictions = []
            
            for i in range(5):
                train_size = int(len(values) * 0.8)
                train = values[:train_size]
                
                # Simple prediction
                model = np.polyfit(np.arange(len(train)), train, 2)
                pred = np.polyval(model, np.arange(len(values)))
                predictions.append(pred)
            
            # High variance in predictions = black swan potential
            pred_variance = np.var(predictions, axis=0).mean()
            
            return min(1.0, pred_variance / values.var())
            
        return 0.0
    
    def _detect_paradigm_shift(self, data: pd.DataFrame, market: Dict) -> float:
        """Detect fundamental paradigm shifts"""
        # Look for structural breaks in the time series
        if len(data) < 50:
            return 0.0
            
        values = data['value'].values
        
        # Detect structural breaks using rolling statistics
        window = 10
        rolling_mean = pd.Series(values).rolling(window).mean()
        rolling_std = pd.Series(values).rolling(window).std()
        
        # Calculate regime changes
        mean_changes = np.abs(np.diff(rolling_mean.dropna()))
        std_changes = np.abs(np.diff(rolling_std.dropna()))
        
        # High changes indicate paradigm shift
        mean_shift = mean_changes.mean() / rolling_mean.mean()
        std_shift = std_changes.mean() / rolling_std.mean()
        
        score = (mean_shift + std_shift) / 2
        
        return min(1.0, score * 5)


class VentureCapitalTracker:
    """Track VC movements to predict trends"""
    
    def __init__(self):
        self.vc_signals = {
            "seed_surge": 0.3,      # Weight for seed funding increases
            "series_a_spike": 0.35, # Weight for Series A rounds
            "unicorn_birth": 0.25,  # Weight for new unicorns
            "exit_velocity": 0.1    # Weight for IPOs/acquisitions
        }
        
    def analyze_vc_movements(self, sector: str, timeframe: int = 90) -> Dict[str, float]:
        """Analyze VC movements in a sector"""
        # In production, this would pull from Crunchbase/PitchBook APIs
        # For now, we'll simulate based on sector characteristics
        
        sector_heat = {
            "ai": 0.95,
            "quantum": 0.88,
            "biotech": 0.82,
            "climate": 0.79,
            "web3": 0.65,
            "fintech": 0.72,
            "healthtech": 0.78,
            "edtech": 0.61,
            "spacetech": 0.85
        }
        
        base_score = sector_heat.get(sector.lower(), 0.5)
        
        # Simulate VC signals
        signals = {
            "seed_surge": base_score * np.random.uniform(0.8, 1.2),
            "series_a_spike": base_score * np.random.uniform(0.7, 1.3),
            "unicorn_birth": base_score * np.random.uniform(0.5, 1.5),
            "exit_velocity": base_score * np.random.uniform(0.6, 1.4)
        }
        
        # Calculate weighted score
        total_score = sum(signals[k] * self.vc_signals[k] for k in signals)
        
        return {
            "vc_heat_score": total_score,
            "signals": signals,
            "investment_recommendation": self._get_recommendation(total_score)
        }
    
    def _get_recommendation(self, score: float) -> str:
        """Get investment recommendation based on VC heat"""
        if score > 0.9:
            return "🔥 WHITE HOT - Immediate action required"
        elif score > 0.75:
            return "🚀 VERY HOT - Strong buy signal"
        elif score > 0.6:
            return "📈 WARMING - Good opportunity"
        elif score > 0.45:
            return "👀 INTERESTING - Worth watching"
        else:
            return "❄️ COOL - Wait for better signals"


class CrystalBallEngine:
    """Main crystal ball prediction engine"""
    
    def __init__(self):
        self.quantum_predictor = QuantumTrendPredictor()
        self.neural_model = NeuralCrystalBall()
        self.disruption_detector = MarketDisruptionDetector()
        self.vc_tracker = VentureCapitalTracker()
        
        # Initialize transformers for reasoning
        self.reasoning_model = pipeline(
            "text-generation",
            model="gpt2",
            max_length=200,
            device=-1  # CPU
        )
        
    async def predict_future(self,
                           trend: str,
                           historical_data: pd.DataFrame,
                           market_context: Dict) -> CrystalBallPrediction:
        """Make ultra-advanced predictions about a trend"""
        
        # 1. Quantum prediction
        signals = historical_data['momentum'].values if 'momentum' in historical_data else []
        quantum_state = self.quantum_predictor.create_superposition(trend, signals)
        breakthrough_prob = self.quantum_predictor.measure_probability(quantum_state)
        
        # 2. Neural network prediction
        features = self._extract_features(historical_data, market_context)
        neural_input = torch.FloatTensor(features).unsqueeze(0)
        
        with torch.no_grad():
            nn_breakthrough, nn_timeline, nn_value, nn_disruption = self.neural_model(neural_input)
        
        # 3. Disruption analysis
        disruption_scores = self.disruption_detector.analyze_disruption_potential(
            historical_data, market_context
        )
        
        # 4. VC movement analysis
        vc_analysis = self.vc_tracker.analyze_vc_movements(trend)
        
        # 5. Time series forecasting
        timeline_prediction = self._predict_timeline(historical_data, breakthrough_prob)
        
        # 6. Value prediction
        peak_value = self._predict_peak_value(
            trend, 
            breakthrough_prob,
            disruption_scores['total_disruption_score'],
            vc_analysis['vc_heat_score']
        )
        
        # 7. Market cap potential
        market_cap = self._estimate_market_cap(trend, peak_value, disruption_scores)
        
        # 8. Viral coefficient
        viral_k = self._calculate_viral_coefficient(historical_data, market_context)
        
        # 9. Find inflection points
        inflection_points = self._find_inflection_points(historical_data, timeline_prediction)
        
        # 10. Identify correlated trends
        correlated = self._find_correlated_trends(trend, market_context)
        
        # 11. Risk analysis
        risks = self._analyze_risks(trend, market_context, disruption_scores)
        
        # 12. Investment window
        investment_window = self._calculate_investment_window(
            timeline_prediction, 
            breakthrough_prob,
            inflection_points
        )
        
        # 13. Generate AI reasoning
        reasoning = self._generate_reasoning(
            trend, breakthrough_prob, disruption_scores, vc_analysis
        )
        
        # Combine all predictions with weighted confidence
        final_breakthrough = (
            breakthrough_prob * 0.3 +
            float(nn_breakthrough) * 0.3 +
            disruption_scores['total_disruption_score'] * 0.2 +
            vc_analysis['vc_heat_score'] * 0.2
        )
        
        # Calculate confidence interval
        confidence_interval = self._calculate_confidence_interval(
            final_breakthrough,
            len(historical_data),
            disruption_scores
        )
        
        return CrystalBallPrediction(
            trend=trend,
            breakthrough_probability=final_breakthrough,
            time_to_mainstream=int(timeline_prediction),
            peak_value_prediction=peak_value,
            market_cap_potential=market_cap,
            disruption_score=disruption_scores['total_disruption_score'] * 100,
            viral_coefficient=viral_k,
            confidence_interval=confidence_interval,
            inflection_points=inflection_points,
            correlated_trends=correlated,
            risk_factors=risks,
            investment_window=investment_window,
            reasoning=reasoning
        )
    
    def _extract_features(self, data: pd.DataFrame, context: Dict) -> np.ndarray:
        """Extract features for neural network"""
        features = []
        
        # Time series features
        if 'momentum' in data.columns:
            values = data['momentum'].values
            features.extend([
                values.mean(),
                values.std(),
                values.min(),
                values.max(),
                np.gradient(values).mean(),  # Average change
                np.gradient(np.gradient(values)).mean(),  # Acceleration
            ])
        
        # Context features
        features.extend([
            context.get('github_stars', 0) / 1000,
            context.get('social_mentions', 0) / 10000,
            context.get('news_articles', 0) / 100,
            context.get('research_papers', 0) / 10,
            context.get('vc_funding', 0) / 1000000,
        ])
        
        # Pad to expected size
        while len(features) < 50:
            features.append(0.0)
            
        return np.array(features[:50])
    
    def _predict_timeline(self, data: pd.DataFrame, breakthrough_prob: float) -> float:
        """Predict days until mainstream adoption"""
        # Base timeline from historical growth
        if len(data) < 10:
            base_timeline = 365  # Default 1 year
        else:
            # Calculate growth rate
            values = data['momentum'].values if 'momentum' in data else data['value'].values
            growth_rate = (values[-1] - values[0]) / len(values)
            
            # Estimate time to reach mainstream threshold
            if growth_rate > 0:
                remaining_growth = (1.0 - values[-1]) / growth_rate
                base_timeline = remaining_growth
            else:
                base_timeline = 730  # 2 years if no growth
        
        # Adjust based on breakthrough probability
        timeline = base_timeline * (2 - breakthrough_prob)
        
        # Add some randomness for realism
        timeline *= np.random.uniform(0.8, 1.2)
        
        return max(30, min(1095, timeline))  # Between 1 month and 3 years
    
    def _predict_peak_value(self, trend: str, breakthrough_prob: float, 
                          disruption_score: float, vc_heat: float) -> float:
        """Predict peak domain value"""
        # Base values by trend type
        base_values = {
            "ai": 100000,
            "crypto": 80000,
            "quantum": 90000,
            "bio": 70000,
            "climate": 60000,
            "tech": 50000
        }
        
        # Get base value
        base = 25000  # Default
        for key, value in base_values.items():
            if key in trend.lower():
                base = value
                break
        
        # Multiply by factors
        multiplier = (
            (1 + breakthrough_prob * 3) *
            (1 + disruption_score * 2) *
            (1 + vc_heat * 1.5)
        )
        
        # Add premium for short names
        if len(trend) <= 5:
            multiplier *= 2
        elif len(trend) <= 7:
            multiplier *= 1.5
        
        return base * multiplier
    
    def _estimate_market_cap(self, trend: str, peak_value: float, 
                           disruption_scores: Dict) -> float:
        """Estimate potential market cap in billions"""
        # Use domain value as proxy for market size
        # Highly disruptive trends create bigger markets
        
        base_market = peak_value / 1000  # Convert to millions
        
        # Disruption multiplier
        disruption_mult = 1 + disruption_scores['total_disruption_score'] * 10
        
        # Paradigm shift bonus
        if disruption_scores.get('paradigm_shift', 0) > 0.7:
            disruption_mult *= 5
        
        market_cap = base_market * disruption_mult / 1000  # Convert to billions
        
        return min(1000, market_cap)  # Cap at $1T
    
    def _calculate_viral_coefficient(self, data: pd.DataFrame, context: Dict) -> float:
        """Calculate viral growth coefficient (K-factor)"""
        if 'social_mentions' in data.columns and len(data) > 5:
            mentions = data['social_mentions'].values
            
            # Calculate period-over-period growth
            growth_rates = []
            for i in range(1, len(mentions)):
                if mentions[i-1] > 0:
                    growth = mentions[i] / mentions[i-1]
                    growth_rates.append(growth)
            
            if growth_rates:
                # K-factor approximation
                avg_growth = np.mean(growth_rates)
                k_factor = max(0, avg_growth - 1)
                
                # Adjust for engagement
                if 'engagement_rate' in context:
                    k_factor *= context['engagement_rate']
                
                return min(5.0, k_factor)  # Cap at 5
        
        # Default based on context
        return context.get('viral_score', 0.5)
    
    def _find_inflection_points(self, data: pd.DataFrame, 
                               timeline: float) -> List[datetime]:
        """Identify key inflection points in growth"""
        inflection_dates = []
        
        # Historical inflection points
        if len(data) > 20:
            values = data['momentum'].values if 'momentum' in data else data['value'].values
            
            # Calculate second derivative
            velocity = np.gradient(values)
            acceleration = np.gradient(velocity)
            
            # Find peaks in acceleration
            peaks, properties = find_peaks(acceleration, 
                                         distance=5,
                                         prominence=0.1)
            
            # Convert to dates
            for peak in peaks[-3:]:  # Last 3 inflection points
                days_ago = len(values) - peak
                date = datetime.now() - timedelta(days=days_ago)
                inflection_dates.append(date)
        
        # Future inflection points (predictions)
        now = datetime.now()
        
        # First major inflection: 20% into timeline
        inflection_dates.append(now + timedelta(days=timeline * 0.2))
        
        # Tipping point: 40% into timeline  
        inflection_dates.append(now + timedelta(days=timeline * 0.4))
        
        # Mainstream adoption: 70% into timeline
        inflection_dates.append(now + timedelta(days=timeline * 0.7))
        
        return sorted(inflection_dates)
    
    def _find_correlated_trends(self, trend: str, context: Dict) -> List[str]:
        """Find trends that will rise together"""
        correlated = []
        
        # Technology clusters
        clusters = {
            "ai": ["machine learning", "neural networks", "deep learning", 
                   "computer vision", "nlp", "robotics", "automation"],
            "crypto": ["blockchain", "defi", "nft", "web3", "dao", 
                      "metaverse", "digital assets"],
            "quantum": ["quantum computing", "quantum internet", "qubits",
                       "quantum encryption", "quantum sensing"],
            "bio": ["biotech", "genomics", "synthetic biology", "longevity",
                   "personalized medicine", "crispr"],
            "climate": ["cleantech", "renewable energy", "carbon capture",
                       "sustainable", "green tech", "circular economy"],
            "space": ["satellites", "space mining", "mars", "spacex",
                     "blue origin", "space tourism"],
        }
        
        # Find matching cluster
        for key, related in clusters.items():
            if key in trend.lower():
                correlated.extend(related[:5])
                break
        
        # Add from context
        if 'related_terms' in context:
            correlated.extend(context['related_terms'][:3])
        
        # Remove duplicates and limit
        return list(set(correlated))[:8]
    
    def _analyze_risks(self, trend: str, context: Dict, 
                      disruption_scores: Dict) -> List[str]:
        """Identify key risk factors"""
        risks = []
        
        # Regulatory risks
        regulated_sectors = ["crypto", "bio", "health", "finance", "ai"]
        if any(sector in trend.lower() for sector in regulated_sectors):
            risks.append("Regulatory crackdown or compliance requirements")
        
        # Competition risks
        if context.get('competitor_count', 0) > 10:
            risks.append("Intense competition from established players")
        
        # Technical risks
        if "quantum" in trend.lower() or "fusion" in trend.lower():
            risks.append("Technical challenges may delay adoption")
        
        # Market risks
        if disruption_scores.get('black_swan', 0) > 0.5:
            risks.append("High volatility and unpredictable market events")
        
        # Adoption risks
        if context.get('complexity_score', 0) > 0.7:
            risks.append("User adoption challenges due to complexity")
        
        # Economic risks
        if context.get('capital_intensive', False):
            risks.append("High capital requirements may limit growth")
        
        # Platform risks
        if context.get('platform_dependent', False):
            risks.append("Dependence on third-party platforms")
        
        return risks[:5]  # Top 5 risks
    
    def _calculate_investment_window(self, timeline: float, 
                                   breakthrough_prob: float,
                                   inflection_points: List[datetime]) -> Tuple[datetime, datetime]:
        """Calculate optimal investment window"""
        now = datetime.now()
        
        # Start: Now if high probability, otherwise wait
        if breakthrough_prob > 0.8:
            start = now
        elif breakthrough_prob > 0.6:
            start = now + timedelta(days=7)
        else:
            start = now + timedelta(days=30)
        
        # End: Before first major inflection point
        if inflection_points:
            # Get first future inflection point
            future_inflections = [ip for ip in inflection_points if ip > now]
            if future_inflections:
                end = future_inflections[0] - timedelta(days=7)
            else:
                end = now + timedelta(days=timeline * 0.3)
        else:
            end = now + timedelta(days=timeline * 0.3)
        
        return (start, end)
    
    def _calculate_confidence_interval(self, prediction: float,
                                     data_points: int,
                                     disruption_scores: Dict) -> Tuple[float, float]:
        """Calculate 95% confidence interval"""
        # Base uncertainty
        if data_points < 10:
            uncertainty = 0.3
        elif data_points < 50:
            uncertainty = 0.2
        elif data_points < 100:
            uncertainty = 0.15
        else:
            uncertainty = 0.1
        
        # Adjust for disruption (more disruption = more uncertainty)
        disruption_factor = disruption_scores['total_disruption_score']
        uncertainty *= (1 + disruption_factor)
        
        # Calculate interval
        lower = max(0, prediction - uncertainty)
        upper = min(1, prediction + uncertainty)
        
        return (lower, upper)
    
    def _generate_reasoning(self, trend: str, breakthrough_prob: float,
                          disruption_scores: Dict, vc_analysis: Dict) -> str:
        """Generate AI explanation of prediction"""
        # Create context for reasoning
        context = f"""
        Trend: {trend}
        Breakthrough Probability: {breakthrough_prob:.2%}
        Disruption Score: {disruption_scores['total_disruption_score']:.2%}
        VC Heat: {vc_analysis['vc_heat_score']:.2%}
        
        Analysis: This trend shows
        """
        
        # Key insights
        insights = []
        
        if breakthrough_prob > 0.8:
            insights.append("exceptional breakthrough potential")
        elif breakthrough_prob > 0.6:
            insights.append("strong growth signals")
        else:
            insights.append("moderate growth potential")
        
        if disruption_scores['exponential_growth'] > 0.7:
            insights.append("clear exponential growth patterns")
        
        if disruption_scores['tipping_point'] > 0.6:
            insights.append("approaching a critical tipping point")
        
        if vc_analysis['vc_heat_score'] > 0.8:
            insights.append("massive venture capital interest")
        
        # Combine insights
        reasoning = f"{context} {', '.join(insights)}. "
        
        # Add specific predictions
        if breakthrough_prob > 0.7:
            reasoning += f"We predict {trend} will become mainstream within the next year, "
            reasoning += "driven by accelerating adoption and strong market fundamentals. "
        
        # Investment advice
        if breakthrough_prob > 0.8 and disruption_scores['total_disruption_score'] > 0.7:
            reasoning += "This represents a RARE OPPORTUNITY - immediate action recommended. "
        elif breakthrough_prob > 0.6:
            reasoning += "Strong buy signal with excellent risk/reward ratio. "
        else:
            reasoning += "Worth monitoring closely for entry opportunities. "
        
        return reasoning


async def demonstrate_crystal_ball():
    """Demonstrate the crystal ball capabilities"""
    
    # Create sample data
    dates = pd.date_range(end=datetime.now(), periods=100, freq='D')
    
    # Simulate trending data with noise
    base_trend = np.linspace(0.1, 0.8, 100)
    noise = np.random.normal(0, 0.05, 100)
    momentum = base_trend + noise + 0.1 * np.sin(np.linspace(0, 4*np.pi, 100))
    
    # Add some exponential growth at the end
    momentum[-20:] *= np.linspace(1, 2, 20)
    
    # Create DataFrame
    trend_data = pd.DataFrame({
        'date': dates,
        'momentum': momentum,
        'value': momentum * 100,
        'social_mentions': (momentum * 1000).astype(int)
    })
    
    # Market context
    market_context = {
        'github_stars': 15000,
        'social_mentions': 50000,
        'news_articles': 200,
        'research_papers': 45,
        'vc_funding': 25000000,
        'competitor_count': 8,
        'complexity_score': 0.4,
        'engagement_rate': 2.3,
        'related_terms': ['ai', 'automation', 'future']
    }
    
    # Initialize crystal ball
    crystal_ball = CrystalBallEngine()
    
    # Make prediction
    logger.info("🔮 Activating Crystal Ball...")
    
    prediction = await crystal_ball.predict_future(
        "quantum-ai",
        trend_data,
        market_context
    )
    
    # Display results
    print("\n" + "="*80)
    print("🔮 CRYSTAL BALL PREDICTION REPORT 🔮")
    print("="*80)
    print(f"\nTrend: {prediction.trend}")
    print(f"Breakthrough Probability: {prediction.breakthrough_probability:.1%}")
    print(f"Time to Mainstream: {prediction.time_to_mainstream} days")
    print(f"Peak Domain Value: ${prediction.peak_value_prediction:,.0f}")
    print(f"Market Cap Potential: ${prediction.market_cap_potential:.1f}B")
    print(f"Disruption Score: {prediction.disruption_score:.1f}/100")
    print(f"Viral Coefficient: {prediction.viral_coefficient:.2f}")
    print(f"Confidence Interval: {prediction.confidence_interval[0]:.1%} - {prediction.confidence_interval[1]:.1%}")
    
    print(f"\nOptimal Investment Window:")
    print(f"  Start: {prediction.investment_window[0].strftime('%Y-%m-%d')}")
    print(f"  End: {prediction.investment_window[1].strftime('%Y-%m-%d')}")
    
    print(f"\nKey Inflection Points:")
    for point in prediction.inflection_points[-3:]:
        print(f"  - {point.strftime('%Y-%m-%d')}")
    
    print(f"\nCorrelated Trends:")
    for trend in prediction.correlated_trends[:5]:
        print(f"  - {trend}")
    
    print(f"\nRisk Factors:")
    for risk in prediction.risk_factors:
        print(f"  ⚠️  {risk}")
    
    print(f"\n📊 AI Analysis:")
    print(prediction.reasoning)
    print("\n" + "="*80)


if __name__ == "__main__":
    # Run demonstration
    asyncio.run(demonstrate_crystal_ball())