"""ML-based pattern recognition for trend prediction"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import pickle
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from loguru import logger

from ..cache.pattern_db import PatternDatabase


class TrendPatternRecognizer:
    """ML-based pattern recognition for trends"""
    
    def __init__(self, model_dir: Optional[Path] = None):
        self.model_dir = model_dir or Path("data/models/patterns")
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.pattern_db = PatternDatabase()
        self.models = {}
        self.scalers = {}
        
        self._load_models()
    
    def _load_models(self):
        """Load or initialize ML models"""
        # Trend cascade predictor
        cascade_model_path = self.model_dir / "cascade_predictor.pkl"
        if cascade_model_path.exists():
            with open(cascade_model_path, 'rb') as f:
                self.models['cascade'] = pickle.load(f)
        else:
            self.models['cascade'] = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
        
        # Anomaly detector for emerging trends
        anomaly_model_path = self.model_dir / "anomaly_detector.pkl"
        if anomaly_model_path.exists():
            with open(anomaly_model_path, 'rb') as f:
                self.models['anomaly'] = pickle.load(f)
        else:
            self.models['anomaly'] = IsolationForest(
                contamination=0.1,
                random_state=42
            )
        
        # Pattern clusterer
        self.models['clusterer'] = DBSCAN(eps=0.3, min_samples=2)
        
        # Feature scalers
        for model_name in ['cascade', 'anomaly']:
            scaler_path = self.model_dir / f"{model_name}_scaler.pkl"
            if scaler_path.exists():
                with open(scaler_path, 'rb') as f:
                    self.scalers[model_name] = pickle.load(f)
            else:
                self.scalers[model_name] = StandardScaler()
    
    def detect_emerging_patterns(self, trends: List[Dict]) -> List[Dict]:
        """Detect emerging patterns in current trends"""
        if not trends:
            return []
        
        # Extract features
        features = []
        for trend in trends:
            feature_vec = self._extract_trend_features(trend)
            features.append(feature_vec)
        
        features = np.array(features)
        
        # Detect anomalies (potential new patterns)
        if features.shape[0] > 10:  # Need enough data
            # Scale features
            if hasattr(self.scalers['anomaly'], 'mean_'):
                scaled_features = self.scalers['anomaly'].transform(features)
            else:
                scaled_features = self.scalers['anomaly'].fit_transform(features)
            
            # Predict anomalies
            anomaly_scores = self.models['anomaly'].fit_predict(scaled_features)
            
            # Identify emerging patterns
            emerging = []
            for i, (trend, score) in enumerate(zip(trends, anomaly_scores)):
                if score == -1:  # Anomaly
                    emerging.append({
                        'trend': trend,
                        'pattern_type': 'emerging',
                        'confidence': self._calculate_anomaly_confidence(features[i]),
                        'similar_historical': self._find_similar_historical(trend)
                    })
            
            return emerging
        
        return []
    
    def predict_cascades(self, parent_trend: str, current_trends: List[str]) -> List[Dict]:
        """Predict cascade trends from a parent trend"""
        # Check historical cascades
        historical_cascades = self.pattern_db.predict_cascade(parent_trend)
        
        # ML-based prediction
        ml_predictions = self._ml_cascade_prediction(parent_trend, current_trends)
        
        # Combine predictions
        combined = self._combine_cascade_predictions(historical_cascades, ml_predictions)
        
        return combined
    
    def _ml_cascade_prediction(self, parent: str, current_trends: List[str]) -> List[Dict]:
        """Use ML to predict cascade trends"""
        predictions = []
        
        # Extract parent features
        parent_features = self._extract_keyword_features(parent)
        
        # Predict likelihood for each potential child
        for trend in current_trends:
            if trend == parent:
                continue
            
            # Extract relationship features
            features = self._extract_cascade_features(parent, trend)
            
            if hasattr(self.models['cascade'], 'predict'):
                try:
                    # Scale features
                    if hasattr(self.scalers['cascade'], 'mean_'):
                        scaled = self.scalers['cascade'].transform([features])
                    else:
                        # Not enough training data yet
                        scaled = [features]
                    
                    # Predict cascade probability
                    probability = self.models['cascade'].predict(scaled)[0]
                    
                    if probability > 0.3:  # Threshold
                        predictions.append({
                            'child_trend': trend,
                            'probability': float(probability),
                            'expected_delay_days': self._estimate_delay(parent, trend),
                            'source': 'ml_model'
                        })
                except Exception as e:
                    logger.debug(f"Cascade prediction error: {e}")
        
        return sorted(predictions, key=lambda x: x['probability'], reverse=True)[:10]
    
    def identify_micro_niches(self, trends: List[Dict]) -> List[Dict]:
        """Identify micro-niches within trends"""
        micro_niches = []
        
        # Group trends by similarity
        if len(trends) < 5:
            return []
        
        # Extract features for clustering
        features = []
        valid_trends = []
        
        for trend in trends:
            try:
                feature_vec = self._extract_trend_features(trend)
                features.append(feature_vec)
                valid_trends.append(trend)
            except:
                continue
        
        if len(features) < 5:
            return []
        
        features = np.array(features)
        
        # Cluster trends
        clusters = self.models['clusterer'].fit_predict(features)
        
        # Analyze each cluster
        cluster_groups = defaultdict(list)
        for trend, cluster_id in zip(valid_trends, clusters):
            if cluster_id != -1:  # Not noise
                cluster_groups[cluster_id].append(trend)
        
        # Identify micro-niches
        for cluster_id, cluster_trends in cluster_groups.items():
            if 2 <= len(cluster_trends) <= 5:  # Small cluster = potential niche
                # Extract common keywords
                common_keywords = self._extract_common_keywords(cluster_trends)
                
                if common_keywords:
                    micro_niches.append({
                        'niche_id': f"niche_{cluster_id}",
                        'keywords': common_keywords,
                        'trends': cluster_trends,
                        'size': len(cluster_trends),
                        'coherence_score': self._calculate_coherence(cluster_trends)
                    })
        
        return micro_niches
    
    def analyze_regional_variations(self, trend: str, regional_data: Dict[str, float]) -> Dict:
        """Analyze regional variations in trend strength"""
        if not regional_data:
            return {}
        
        # Calculate statistics
        values = list(regional_data.values())
        mean_strength = np.mean(values)
        std_strength = np.std(values)
        
        # Identify hot regions
        hot_regions = []
        cold_regions = []
        
        for region, strength in regional_data.items():
            z_score = (strength - mean_strength) / (std_strength + 1e-6)
            
            if z_score > 1.5:
                hot_regions.append({
                    'region': region,
                    'strength': strength,
                    'z_score': z_score
                })
            elif z_score < -1.5:
                cold_regions.append({
                    'region': region,
                    'strength': strength,
                    'z_score': z_score
                })
        
        # Sort by strength
        hot_regions.sort(key=lambda x: x['strength'], reverse=True)
        cold_regions.sort(key=lambda x: x['strength'])
        
        return {
            'trend': trend,
            'global_average': mean_strength,
            'variation': std_strength,
            'hot_regions': hot_regions[:5],
            'cold_regions': cold_regions[:5],
            'expansion_potential': len(cold_regions) / len(regional_data)
        }
    
    def _extract_trend_features(self, trend: Dict) -> np.ndarray:
        """Extract features from a trend"""
        features = []
        
        # Basic metrics
        features.append(trend.get('frequency', 0))
        features.append(trend.get('trend_score', 0))
        features.append(len(trend.get('keywords', [])))
        features.append(len(trend.get('sources', [])))
        
        # Source diversity
        source_types = set()
        for source in trend.get('sources', []):
            if 'twitter' in source or 'reddit' in source:
                source_types.add('social')
            elif 'github' in source or 'hackernews' in source:
                source_types.add('tech')
            elif 'news' in source:
                source_types.add('media')
        features.append(len(source_types))
        
        # Temporal features
        if 'first_seen' in trend:
            try:
                first_seen = datetime.fromisoformat(trend['first_seen'])
                age_days = (datetime.now() - first_seen).days
                features.append(age_days)
            except:
                features.append(0)
        else:
            features.append(0)
        
        # Growth rate (simplified)
        features.append(trend.get('growth_rate', 0))
        
        return np.array(features)
    
    def _extract_keyword_features(self, keyword: str) -> np.ndarray:
        """Extract features from a keyword"""
        features = []
        
        # Length features
        features.append(len(keyword))
        features.append(len(keyword.split('-')))  # Compound words
        
        # Character features
        features.append(sum(c.isdigit() for c in keyword))
        features.append(sum(c.isupper() for c in keyword))
        
        # Domain-friendly score
        features.append(1.0 if keyword.replace('-', '').isalnum() else 0.0)
        
        return np.array(features)
    
    def _extract_cascade_features(self, parent: str, child: str) -> np.ndarray:
        """Extract features for cascade prediction"""
        features = []
        
        # Keyword similarity
        parent_words = set(parent.lower().split('-'))
        child_words = set(child.lower().split('-'))
        
        intersection = len(parent_words & child_words)
        union = len(parent_words | child_words)
        
        features.append(intersection / union if union > 0 else 0)  # Jaccard similarity
        features.append(intersection)  # Absolute overlap
        
        # Length similarity
        features.append(abs(len(parent) - len(child)) / max(len(parent), len(child)))
        
        # Semantic features (simplified)
        features.append(1.0 if parent in child or child in parent else 0.0)
        
        # Industry alignment (simplified)
        tech_keywords = {'ai', 'ml', 'tech', 'data', 'cloud', 'crypto', 'web'}
        parent_tech = any(kw in parent.lower() for kw in tech_keywords)
        child_tech = any(kw in child.lower() for kw in tech_keywords)
        features.append(1.0 if parent_tech == child_tech else 0.0)
        
        return np.array(features)
    
    def _calculate_anomaly_confidence(self, features: np.ndarray) -> float:
        """Calculate confidence for anomaly detection"""
        # Simple heuristic based on feature values
        # High frequency + multiple sources = higher confidence
        frequency = features[0]
        source_count = features[3]
        
        confidence = min((frequency / 100) * (source_count / 5), 1.0)
        return confidence
    
    def _find_similar_historical(self, trend: Dict) -> List[Dict]:
        """Find similar historical patterns"""
        keywords = trend.get('keywords', [])
        if not keywords:
            return []
        
        similar = self.pattern_db.find_matching_patterns(keywords, threshold=0.4)
        return similar[:3]  # Top 3 similar patterns
    
    def _combine_cascade_predictions(self, 
                                   historical: List[Dict],
                                   ml_predictions: List[Dict]) -> List[Dict]:
        """Combine historical and ML cascade predictions"""
        combined = {}
        
        # Add historical predictions
        for pred in historical:
            child = pred['child_trend']
            combined[child] = {
                'child_trend': child,
                'confidence': pred['confidence'] * 0.6,  # Weight historical
                'expected_delay_days': pred['expected_delay_days'],
                'sources': ['historical']
            }
        
        # Add/update with ML predictions
        for pred in ml_predictions:
            child = pred['child_trend']
            if child in combined:
                # Average the predictions
                combined[child]['confidence'] = (
                    combined[child]['confidence'] + pred['probability'] * 0.4
                ) / 2
                combined[child]['sources'].append('ml')
            else:
                combined[child] = {
                    'child_trend': child,
                    'confidence': pred['probability'] * 0.4,
                    'expected_delay_days': pred['expected_delay_days'],
                    'sources': ['ml']
                }
        
        # Sort by confidence
        results = list(combined.values())
        results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return results[:10]
    
    def _estimate_delay(self, parent: str, child: str) -> int:
        """Estimate cascade delay in days"""
        # Simple heuristic - could be learned from data
        similarity = len(set(parent.split('-')) & set(child.split('-')))
        
        if similarity > 0:
            return 30  # Close relationship = 1 month
        else:
            return 90  # Distant relationship = 3 months
    
    def _extract_common_keywords(self, trends: List[Dict]) -> List[str]:
        """Extract common keywords from trend cluster"""
        all_keywords = []
        
        for trend in trends:
            all_keywords.extend(trend.get('keywords', []))
        
        # Count frequencies
        keyword_counts = defaultdict(int)
        for kw in all_keywords:
            keyword_counts[kw] += 1
        
        # Find keywords in at least half the trends
        min_count = len(trends) // 2
        common = [kw for kw, count in keyword_counts.items() if count >= min_count]
        
        return common
    
    def _calculate_coherence(self, trends: List[Dict]) -> float:
        """Calculate coherence score for trend cluster"""
        if len(trends) < 2:
            return 0.0
        
        # Calculate pairwise keyword similarity
        similarities = []
        
        for i in range(len(trends)):
            for j in range(i + 1, len(trends)):
                kw1 = set(trends[i].get('keywords', []))
                kw2 = set(trends[j].get('keywords', []))
                
                if kw1 and kw2:
                    similarity = len(kw1 & kw2) / len(kw1 | kw2)
                    similarities.append(similarity)
        
        return np.mean(similarities) if similarities else 0.0
    
    def save_models(self):
        """Save trained models to disk"""
        for name, model in self.models.items():
            if hasattr(model, 'predict'):  # Trained model
                model_path = self.model_dir / f"{name}_predictor.pkl"
                with open(model_path, 'wb') as f:
                    pickle.dump(model, f)
        
        for name, scaler in self.scalers.items():
            if hasattr(scaler, 'mean_'):  # Fitted scaler
                scaler_path = self.model_dir / f"{name}_scaler.pkl"
                with open(scaler_path, 'wb') as f:
                    pickle.dump(scaler, f)