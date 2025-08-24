"""Machine learning models for domain valuation"""

import pickle
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from loguru import logger

from .models import DomainFeatures, MarketComparable


class DomainValuePredictor:
    """ML model for predicting domain values"""
    
    def __init__(self, model_path: Optional[Path] = None):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_importance = {}
        
        if model_path and model_path.exists():
            self.load_model(model_path)
        else:
            self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the ML model"""
        # Use ensemble of models for better predictions
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42,
            loss='huber'  # Robust to outliers
        )
        
        # Train on synthetic data if no real data available
        self._train_on_synthetic_data()
    
    def _train_on_synthetic_data(self):
        """Train on synthetic data for initial model"""
        logger.info("Training on synthetic domain data")
        
        # Generate synthetic training data
        X_train = []
        y_train = []
        
        # Generate various domain examples
        for _ in range(1000):
            # Random features
            length = np.random.randint(3, 20)
            pronounceability = np.random.uniform(0.3, 1.0)
            memorability = np.random.uniform(0.2, 1.0)
            brandability = np.random.uniform(0.2, 1.0)
            tld_score = np.random.choice([0.4, 0.6, 0.8, 0.9, 1.0])
            
            # Create feature vector
            features = np.array([
                length,
                1,  # word_count
                float(np.random.random() < 0.2),  # has_numbers
                float(np.random.random() < 0.1),  # has_hyphens
                pronounceability,
                memorability,
                pronounceability * 0.8,  # typability correlated
                np.random.uniform(0.3, 0.9),  # keyword_relevance
                np.random.uniform(0.3, 0.8),  # industry_alignment
                np.random.uniform(0.5, 0.9),  # sentiment
                tld_score,
                500 * (20 - length) * tld_score,  # similar_sales_avg
                np.random.randint(100, 5000),  # search_volume
                memorability * 0.9,  # seo_friendliness
                brandability,
                max(1, length // 3),  # syllable_count
                1.0 - pronounceability  # phonetic_complexity
            ])
            
            # Calculate synthetic price based on features
            price = self._calculate_synthetic_price(
                length, tld_score, brandability, memorability, pronounceability
            )
            
            X_train.append(features)
            y_train.append(np.log1p(price))  # Log transform for better distribution
        
        X_train = np.array(X_train)
        y_train = np.array(y_train)
        
        # Fit scaler and model
        X_scaled = self.scaler.fit_transform(X_train)
        self.model.fit(X_scaled, y_train)
        
        # Calculate feature importance
        if hasattr(self.model, 'feature_importances_'):
            feature_names = [
                "length", "word_count", "has_numbers", "has_hyphens",
                "pronounceability", "memorability", "typability",
                "keyword_relevance", "industry_alignment", "sentiment",
                "tld_premium", "similar_sales", "search_volume",
                "seo_friendliness", "brandability", "syllables", "phonetic_complexity"
            ]
            
            for name, importance in zip(feature_names, self.model.feature_importances_):
                self.feature_importance[name] = importance
    
    def _calculate_synthetic_price(self, length: int, tld_score: float,
                                 brandability: float, memorability: float,
                                 pronounceability: float) -> float:
        """Calculate synthetic price for training data"""
        # Base price influenced by length
        if length <= 3:
            base = 50000
        elif length <= 4:
            base = 20000
        elif length <= 5:
            base = 10000
        elif length <= 6:
            base = 5000
        elif length <= 8:
            base = 2000
        else:
            base = 500
        
        # Apply multipliers
        price = base
        price *= tld_score  # TLD influence
        price *= (brandability ** 2)  # Brandability is very important
        price *= memorability
        price *= pronounceability
        
        # Add some noise
        price *= np.random.uniform(0.7, 1.3)
        
        return max(100, price)
    
    def predict(self, features: DomainFeatures) -> Tuple[float, Tuple[float, float]]:
        """
        Predict domain value with confidence interval
        
        Returns:
            (predicted_value, (lower_bound, upper_bound))
        """
        if self.model is None:
            raise ValueError("Model not initialized")
        
        # Convert to feature array
        X = features.to_array().reshape(1, -1)
        X_scaled = self.scaler.transform(X)
        
        # Make prediction
        log_price = self.model.predict(X_scaled)[0]
        price = np.expm1(log_price)  # Inverse of log1p
        
        # Calculate confidence interval (simplified)
        # In production, use proper prediction intervals
        uncertainty = 0.3  # 30% uncertainty
        lower = price * (1 - uncertainty)
        upper = price * (1 + uncertainty)
        
        return price, (lower, upper)
    
    def predict_batch(self, features_list: List[DomainFeatures]) -> List[Tuple[float, Tuple[float, float]]]:
        """Predict values for multiple domains"""
        predictions = []
        
        for features in features_list:
            try:
                pred = self.predict(features)
                predictions.append(pred)
            except Exception as e:
                logger.error(f"Prediction failed: {e}")
                predictions.append((1000.0, (500.0, 2000.0)))  # Default
        
        return predictions
    
    def update_with_sale(self, features: DomainFeatures, sale_price: float):
        """Update model with new sale data (online learning)"""
        # In production, this would retrain or fine-tune the model
        # For now, just log it
        logger.info(f"Recording sale: ${sale_price}")
    
    def save_model(self, path: Path):
        """Save model to disk"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_importance': self.feature_importance
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, path: Path):
        """Load model from disk"""
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_importance = model_data.get('feature_importance', {})


class ROIPredictor:
    """Predict ROI and time to profit"""
    
    def __init__(self):
        self.growth_rates = {
            "high_growth": 0.15,  # 15% monthly
            "medium_growth": 0.08,  # 8% monthly
            "low_growth": 0.03,   # 3% monthly
            "stable": 0.01,       # 1% monthly
        }
    
    def predict_roi(self, 
                   current_value: float,
                   features: DomainFeatures,
                   holding_months: int = 12) -> Tuple[float, int]:
        """
        Predict ROI and time to profit
        
        Returns:
            (roi_percentage, months_to_profit)
        """
        # Determine growth category based on features
        growth_category = self._categorize_growth(features)
        monthly_rate = self.growth_rates[growth_category]
        
        # Calculate future value
        future_value = current_value * ((1 + monthly_rate) ** holding_months)
        
        # Assume 20% transaction costs (registration, listing, negotiation)
        transaction_costs = current_value * 0.2
        net_profit = future_value - current_value - transaction_costs
        
        roi = (net_profit / current_value) * 100
        
        # Calculate time to break even
        months_to_profit = 0
        value = current_value
        while value < current_value + transaction_costs and months_to_profit < 60:
            value *= (1 + monthly_rate)
            months_to_profit += 1
        
        return roi, months_to_profit
    
    def _categorize_growth(self, features: DomainFeatures) -> str:
        """Categorize domain growth potential"""
        score = 0
        
        # Length bonus
        if features.length <= 5:
            score += 3
        elif features.length <= 7:
            score += 2
        elif features.length <= 10:
            score += 1
        
        # Quality bonus
        if features.brandability_index >= 0.8:
            score += 2
        if features.memorability_score >= 0.8:
            score += 1
        if features.pronounceability_score >= 0.8:
            score += 1
        
        # TLD bonus
        if features.tld_premium_score >= 0.9:
            score += 2
        elif features.tld_premium_score >= 0.8:
            score += 1
        
        # Industry bonus
        if features.industry_alignment >= 0.7:
            score += 1
        
        # Categorize
        if score >= 8:
            return "high_growth"
        elif score >= 5:
            return "medium_growth"
        elif score >= 3:
            return "low_growth"
        else:
            return "stable"


class ComparablesFinder:
    """Find comparable domain sales"""
    
    def __init__(self):
        # In production, this would connect to a sales database
        self.sample_sales = self._load_sample_sales()
    
    def _load_sample_sales(self) -> List[MarketComparable]:
        """Load sample sales data"""
        # Sample data for demonstration
        from datetime import datetime, timedelta
        
        samples = [
            ("ai.com", 5000000, 180, "Sedo"),
            ("data.io", 100000, 90, "GoDaddy"),
            ("cloud.app", 50000, 60, "Afternic"),
            ("smart.ai", 25000, 30, "Direct"),
            ("techpro.com", 15000, 120, "Sedo"),
            ("webapp.io", 8000, 45, "Flippa"),
            ("myapp.com", 12000, 200, "GoDaddy"),
            ("cryptopay.io", 35000, 15, "Direct"),
        ]
        
        comparables = []
        for domain, price, days_ago, venue in samples:
            comp = MarketComparable(
                domain=domain,
                sale_price=price,
                sale_date=datetime.utcnow() - timedelta(days=days_ago),
                similarity_score=0.0,  # Will be calculated
                venue=venue
            )
            comparables.append(comp)
        
        return comparables
    
    def find_comparables(self, 
                        features: DomainFeatures,
                        domain: str,
                        limit: int = 5) -> List[MarketComparable]:
        """Find most similar domain sales"""
        # Calculate similarity for each comparable
        scored_comps = []
        
        for comp in self.sample_sales:
            similarity = self._calculate_similarity(domain, comp.domain, features)
            comp.similarity_score = similarity
            scored_comps.append(comp)
        
        # Sort by similarity and return top matches
        scored_comps.sort(key=lambda x: x.similarity_score, reverse=True)
        
        return scored_comps[:limit]
    
    def _calculate_similarity(self, 
                            domain1: str,
                            domain2: str,
                            features: DomainFeatures) -> float:
        """Calculate similarity between domains"""
        score = 0.0
        
        # Length similarity
        d1_name = domain1.split('.')[0]
        d2_name = domain2.split('.')[0]
        
        length_diff = abs(len(d1_name) - len(d2_name))
        if length_diff == 0:
            score += 0.3
        elif length_diff == 1:
            score += 0.2
        elif length_diff == 2:
            score += 0.1
        
        # TLD similarity
        d1_tld = domain1.split('.')[-1] if '.' in domain1 else ''
        d2_tld = domain2.split('.')[-1] if '.' in domain2 else ''
        
        if d1_tld == d2_tld:
            score += 0.3
        elif d1_tld in ['com', 'net', 'org'] and d2_tld in ['com', 'net', 'org']:
            score += 0.2
        elif d1_tld in ['io', 'ai', 'app'] and d2_tld in ['io', 'ai', 'app']:
            score += 0.2
        
        # Pattern similarity
        if d1_name.endswith(d2_name[-2:]) or d2_name.endswith(d1_name[-2:]):
            score += 0.1
        
        # Industry similarity (simplified)
        tech_keywords = ['tech', 'app', 'cloud', 'data', 'ai', 'crypto', 'web']
        d1_tech = any(kw in d1_name.lower() for kw in tech_keywords)
        d2_tech = any(kw in d2_name.lower() for kw in tech_keywords)
        
        if d1_tech == d2_tech:
            score += 0.2
        
        # Character overlap
        chars1 = set(d1_name.lower())
        chars2 = set(d2_name.lower())
        overlap = len(chars1.intersection(chars2)) / max(len(chars1), len(chars2))
        score += overlap * 0.1
        
        return min(1.0, score)