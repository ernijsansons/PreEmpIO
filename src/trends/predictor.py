"""Advanced trend prediction using ML and AI"""

import json
import math
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from loguru import logger
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler

from ..config import settings
from ..utils import cached, NetworkClient
from .base import TrendPrediction, TrendSignal

# Try to import Prophet for time series
try:
    from prophet import Prophet
    HAS_PROPHET = True
except ImportError:
    HAS_PROPHET = False
    logger.warning("Prophet not available, using simplified prediction")

# Try to import transformers for AI analysis
try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False
    logger.warning("Transformers not available, using heuristic prediction")


class TrendPredictor:
    """Predicts future trend momentum using multiple techniques"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.ai_analyzer = None
        
        if HAS_TRANSFORMERS and settings.has_ai_apis:
            try:
                self.ai_analyzer = pipeline(
                    "text-generation",
                    model="gpt2",
                    device=-1  # CPU
                )
            except Exception as e:
                logger.warning(f"Failed to load AI model: {e}")
    
    def predict_trends(self, signals_by_term: Dict[str, List[TrendSignal]]) -> List[TrendPrediction]:
        """Predict future momentum for each term"""
        predictions = []
        
        for term, signals in signals_by_term.items():
            if not signals:
                continue
            
            # Aggregate current momentum
            current_momentum = self._calculate_current_momentum(signals)
            
            # Predict future momentum
            predicted_momentum = self._predict_momentum(term, signals, current_momentum)
            
            # Calculate confidence
            confidence = self._calculate_confidence(signals, current_momentum, predicted_momentum)
            
            # Get trend metadata
            metadata = self._analyze_trend_metadata(term, signals)
            
            prediction = TrendPrediction(
                term=term,
                current_momentum=current_momentum,
                predicted_momentum=predicted_momentum,
                confidence=confidence,
                signals=signals,
                metadata=metadata
            )
            
            predictions.append(prediction)
        
        # Sort by investment score
        predictions.sort(key=lambda p: p.investment_score, reverse=True)
        
        return predictions
    
    def _calculate_current_momentum(self, signals: List[TrendSignal]) -> float:
        """Calculate weighted current momentum from signals"""
        if not signals:
            return 0.0
        
        # Weight by source importance and recency
        total_weight = 0
        weighted_sum = 0
        
        for signal in signals:
            # Recency weight (decay over 30 days)
            age_days = (datetime.utcnow() - signal.timestamp).days
            recency_weight = math.exp(-age_days / 30)
            
            # Source weight from config
            source_weight = self._get_source_weight(signal.source)
            
            # Confidence weight
            confidence_weight = signal.confidence
            
            # Combined weight
            weight = recency_weight * source_weight * confidence_weight
            
            weighted_sum += signal.score * weight
            total_weight += weight
        
        if total_weight == 0:
            return 0.0
        
        return min(1.0, weighted_sum / total_weight)
    
    def _predict_momentum(self, term: str, signals: List[TrendSignal], current: float) -> float:
        """Predict future momentum using multiple methods"""
        predictions = []
        
        # Method 1: Trend extrapolation
        trend_prediction = self._extrapolate_trend(signals)
        if trend_prediction is not None:
            predictions.append(trend_prediction)
        
        # Method 2: Signal pattern analysis
        pattern_prediction = self._analyze_signal_patterns(signals, current)
        predictions.append(pattern_prediction)
        
        # Method 3: Cross-correlation with successful trends
        correlation_prediction = self._correlate_with_successes(term, signals)
        predictions.append(correlation_prediction)
        
        # Method 4: AI-based prediction (if available)
        if self.ai_analyzer:
            ai_prediction = self._ai_predict(term, current)
            if ai_prediction is not None:
                predictions.append(ai_prediction)
        
        # Ensemble prediction
        if predictions:
            return sum(predictions) / len(predictions)
        
        # Fallback: Simple growth heuristic
        return min(1.0, current * 1.3)
    
    def _extrapolate_trend(self, signals: List[TrendSignal]) -> Optional[float]:
        """Extrapolate trend using time series analysis"""
        if len(signals) < 3:
            return None
        
        # Group signals by day
        daily_scores = defaultdict(list)
        for signal in signals:
            day = signal.timestamp.date()
            daily_scores[day].append(signal.score)
        
        # Average daily scores
        dates = sorted(daily_scores.keys())
        scores = [np.mean(daily_scores[d]) for d in dates]
        
        if len(scores) < 3:
            return None
        
        if HAS_PROPHET and len(scores) >= 7:
            # Use Prophet for prediction
            df = pd.DataFrame({
                'ds': dates,
                'y': scores
            })
            
            try:
                model = Prophet(daily_seasonality=False, yearly_seasonality=False)
                model.fit(df)
                
                # Predict 30 days ahead
                future = model.make_future_dataframe(periods=30)
                forecast = model.predict(future)
                
                # Get prediction for 30 days from now
                future_value = forecast.iloc[-1]['yhat']
                return max(0.0, min(1.0, future_value))
            
            except Exception as e:
                logger.warning(f"Prophet prediction failed: {e}")
        
        # Fallback: Linear extrapolation
        if len(scores) >= 2:
            # Calculate trend
            x = np.arange(len(scores))
            slope, intercept = np.polyfit(x, scores, 1)
            
            # Predict 30 days ahead
            future_x = len(scores) + 30
            future_value = slope * future_x + intercept
            
            return max(0.0, min(1.0, future_value))
        
        return None
    
    def _analyze_signal_patterns(self, signals: List[TrendSignal], current: float) -> float:
        """Analyze signal patterns to predict growth"""
        if not signals:
            return current
        
        # Extract features
        features = []
        
        # Source diversity
        sources = set(s.source for s in signals)
        source_diversity = len(sources) / 6  # Normalize by max sources
        features.append(source_diversity)
        
        # Score variance (low variance = stable trend)
        scores = [s.score for s in signals]
        score_variance = np.var(scores) if len(scores) > 1 else 0
        features.append(1 - min(score_variance, 1))  # Invert so stability is positive
        
        # Growth rate
        if len(signals) >= 2:
            recent = [s.score for s in sorted(signals, key=lambda x: x.timestamp)[-3:]]
            older = [s.score for s in sorted(signals, key=lambda x: x.timestamp)[:3]]
            growth_rate = (np.mean(recent) - np.mean(older)) / max(np.mean(older), 0.1)
            features.append(min(growth_rate, 1))
        else:
            features.append(0.5)
        
        # High-signal presence
        high_signals = sum(1 for s in signals if s.score > 0.7)
        high_signal_ratio = high_signals / len(signals)
        features.append(high_signal_ratio)
        
        # Weighted feature combination
        weights = [0.2, 0.2, 0.4, 0.2]  # Growth rate gets highest weight
        pattern_score = sum(f * w for f, w in zip(features, weights))
        
        # Combine with current momentum
        predicted = current + (pattern_score * 0.3)
        
        return min(1.0, predicted)
    
    def _correlate_with_successes(self, term: str, signals: List[TrendSignal]) -> float:
        """Correlate with historically successful trends"""
        # Historical success patterns (would be loaded from database in production)
        success_patterns = {
            "high_github_low_google": {"github": 0.8, "google": 0.3, "success": 0.85},
            "arxiv_spike": {"arxiv": 0.7, "success": 0.80},
            "hackernews_sustained": {"hackernews": 0.6, "duration": 30, "success": 0.75},
            "multi_source_convergence": {"sources": 4, "min_score": 0.5, "success": 0.90}
        }
        
        # Calculate similarity to success patterns
        correlations = []
        
        # Pattern 1: High GitHub, Low Google (early technical adoption)
        github_score = max([s.score for s in signals if s.source == "GitHub"], default=0)
        google_score = max([s.score for s in signals if s.source == "GoogleTrends"], default=0)
        
        if github_score > 0.7 and google_score < 0.4:
            correlations.append(0.85)
        
        # Pattern 2: ArXiv spike (research breakthrough)
        arxiv_score = max([s.score for s in signals if s.source == "ArXiv"], default=0)
        if arxiv_score > 0.7:
            correlations.append(0.80)
        
        # Pattern 3: Multi-source convergence
        sources = set(s.source for s in signals)
        avg_score = np.mean([s.score for s in signals])
        if len(sources) >= 4 and avg_score > 0.5:
            correlations.append(0.90)
        
        if correlations:
            return max(correlations)
        
        # Default correlation
        return 0.5 + (len(sources) * 0.05)
    
    def _ai_predict(self, term: str, current: float) -> Optional[float]:
        """Use AI to predict trend potential"""
        if not self.ai_analyzer:
            return None
        
        try:
            # Create prompt for trend analysis
            prompt = f"The term '{term}' currently has {current:.1%} momentum in tech trends. In 6 months, this will likely"
            
            # Generate prediction
            result = self.ai_analyzer(
                prompt,
                max_length=50,
                num_return_sequences=1,
                temperature=0.7
            )
            
            # Parse AI response for sentiment
            response = result[0]['generated_text'].lower()
            
            # Simple sentiment analysis
            if any(word in response for word in ["increase", "grow", "rise", "explode", "dominant"]):
                return min(1.0, current * 1.5)
            elif any(word in response for word in ["decrease", "fall", "decline", "fade"]):
                return current * 0.8
            else:
                return current * 1.1
        
        except Exception as e:
            logger.warning(f"AI prediction failed: {e}")
            return None
    
    def _calculate_confidence(self, signals: List[TrendSignal], current: float, predicted: float) -> float:
        """Calculate prediction confidence"""
        factors = []
        
        # Factor 1: Number of signals (more signals = higher confidence)
        signal_confidence = min(len(signals) / 10, 1.0)
        factors.append(signal_confidence)
        
        # Factor 2: Source diversity
        sources = set(s.source for s in signals)
        diversity_confidence = len(sources) / 6
        factors.append(diversity_confidence)
        
        # Factor 3: Signal agreement (low variance = high confidence)
        scores = [s.score for s in signals]
        if len(scores) > 1:
            variance = np.var(scores)
            agreement_confidence = 1 - min(variance / 0.25, 1.0)
        else:
            agreement_confidence = 0.5
        factors.append(agreement_confidence)
        
        # Factor 4: Prediction reasonableness
        growth_rate = (predicted - current) / max(current, 0.1)
        if 0 <= growth_rate <= 1:
            reasonableness = 1.0
        elif -0.5 <= growth_rate < 0:
            reasonableness = 0.7
        else:
            reasonableness = 0.3
        factors.append(reasonableness)
        
        # Weighted average
        weights = [0.25, 0.25, 0.3, 0.2]
        confidence = sum(f * w for f, w in zip(factors, weights))
        
        return confidence
    
    def _analyze_trend_metadata(self, term: str, signals: List[TrendSignal]) -> Dict[str, any]:
        """Analyze and extract trend metadata"""
        metadata = {
            "sources": list(set(s.source for s in signals)),
            "first_seen": min(s.timestamp for s in signals),
            "last_seen": max(s.timestamp for s in signals),
            "peak_score": max(s.score for s in signals),
            "avg_score": np.mean([s.score for s in signals]),
            "signal_count": len(signals)
        }
        
        # Industry classification
        metadata["industries"] = self._classify_industries(term, signals)
        
        # Growth stage
        metadata["growth_stage"] = self._classify_growth_stage(signals)
        
        # Related terms from signal metadata
        related = set()
        for signal in signals:
            if signal.metadata:
                # Extract related terms from various metadata fields
                for key in ["top_repo", "top_story", "top_subreddit"]:
                    if key in signal.metadata and signal.metadata[key]:
                        related.add(str(signal.metadata[key]).lower())
        
        metadata["related_terms"] = list(related)[:10]
        
        return metadata
    
    def _classify_industries(self, term: str, signals: List[TrendSignal]) -> List[str]:
        """Classify which industries the trend belongs to"""
        industries = set()
        
        # Keyword-based classification
        term_lower = term.lower()
        
        industry_keywords = {
            "ai": ["ai", "ml", "neural", "deep learning", "gpt", "llm"],
            "blockchain": ["blockchain", "crypto", "defi", "web3", "nft", "dao"],
            "biotech": ["bio", "gene", "crispr", "therapy", "drug", "pharma"],
            "cleantech": ["clean", "renewable", "solar", "wind", "carbon", "sustainable"],
            "fintech": ["fin", "payment", "banking", "trading", "invest"],
            "healthtech": ["health", "medical", "wellness", "fitness", "therapy"],
            "edtech": ["edu", "learn", "course", "tutorial", "academic"],
            "robotics": ["robot", "automat", "drone", "autonomous"],
            "quantum": ["quantum", "qubit"],
            "space": ["space", "satellite", "orbit", "astro"]
        }
        
        for industry, keywords in industry_keywords.items():
            if any(kw in term_lower for kw in keywords):
                industries.add(industry)
        
        # Source-based classification
        for signal in signals:
            if signal.source == "ArXiv" and signal.metadata:
                categories = signal.metadata.get("categories", [])
                if any("cs." in cat for cat in categories):
                    industries.add("ai")
                if any("quant" in cat for cat in categories):
                    industries.add("quantum")
        
        return list(industries) or ["general_tech"]
    
    def _classify_growth_stage(self, signals: List[TrendSignal]) -> str:
        """Classify the growth stage of the trend"""
        if not signals:
            return "unknown"
        
        # Calculate metrics
        avg_score = np.mean([s.score for s in signals])
        max_score = max(s.score for s in signals)
        sources = set(s.source for s in signals)
        
        # Time-based analysis
        sorted_signals = sorted(signals, key=lambda x: x.timestamp)
        if len(sorted_signals) >= 2:
            early_avg = np.mean([s.score for s in sorted_signals[:len(sorted_signals)//2]])
            late_avg = np.mean([s.score for s in sorted_signals[len(sorted_signals)//2:]])
            growth_rate = (late_avg - early_avg) / max(early_avg, 0.1)
        else:
            growth_rate = 0
        
        # Classify stage
        if avg_score < 0.2:
            return "pre_emergence"
        elif avg_score < 0.4 and growth_rate > 0.2:
            return "emerging"
        elif avg_score < 0.6 and len(sources) >= 3:
            return "growing"
        elif avg_score < 0.8:
            return "established"
        elif avg_score >= 0.8 and growth_rate < 0.1:
            return "mature"
        else:
            return "accelerating"
    
    def _get_source_weight(self, source: str) -> float:
        """Get weight for a specific source"""
        weights = {
            "GoogleTrends": 1.3,
            "GitHub": 1.2,
            "ArXiv": 1.2,
            "HackerNews": 1.1,
            "ProductHunt": 1.1,
            "Reddit": 1.0
        }
        return weights.get(source, 1.0)