"""Main trend engine that orchestrates all trend sources and prediction"""

import asyncio
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple

from loguru import logger

from ..config import settings
from ..utils import PerformanceTimer, async_batch_process
from .base import TrendPrediction, TrendSignal
from .predictor import TrendPredictor
from .sources import (
    ArxivTrendSource,
    GitHubTrendSource,
    GoogleTrendSource,
    HackerNewsTrendSource,
    ProductHuntTrendSource,
    RedditTrendSource,
    TrendSource
)
from .fusion import TrendFusionEngine


class TrendEngine:
    """Advanced trend detection and prediction engine"""
    
    def __init__(self):
        self.sources = self._initialize_sources()
        self.predictor = TrendPredictor()
        self.fusion_engine = TrendFusionEngine()
        self._cache = {}
    
    def _initialize_sources(self) -> List[TrendSource]:
        """Initialize all available trend sources"""
        sources = []
        
        # Always available sources
        sources.append(GitHubTrendSource())
        sources.append(HackerNewsTrendSource())
        sources.append(GoogleTrendSource())
        sources.append(RedditTrendSource())
        sources.append(ArxivTrendSource())
        
        # Conditional sources
        if settings.product_hunt_token:
            sources.append(ProductHuntTrendSource())
        
        logger.info(f"Initialized {len(sources)} trend sources")
        return sources
    
    async def analyze_trends(self, 
                           seed_terms: List[str],
                           discover_new: bool = True,
                           max_terms: int = 100) -> List[TrendPrediction]:
        """
        Analyze trends for given seed terms and optionally discover new ones
        
        Args:
            seed_terms: Initial terms to analyze
            discover_new: Whether to discover related trending terms
            max_terms: Maximum number of terms to analyze
        
        Returns:
            List of trend predictions sorted by investment score
        """
        with PerformanceTimer("Trend analysis"):
            # Step 1: Discover additional terms if requested
            all_terms = set(seed_terms)
            
            if discover_new:
                logger.info("Discovering new trending terms...")
                discovered = await self._discover_trends(seed_terms, limit=max_terms * 2)
                all_terms.update(discovered)
                logger.info(f"Discovered {len(discovered)} additional terms")
            
            # Limit to max_terms
            all_terms = list(all_terms)[:max_terms]
            logger.info(f"Analyzing {len(all_terms)} total terms")
            
            # Step 2: Fetch signals for all terms
            signals_by_term = await self._fetch_all_signals(all_terms)
            
            # Step 3: Predict future momentum with basic predictor
            basic_predictions = self.predictor.predict_trends(signals_by_term)
            
            # Step 3.5: Apply fusion engine for enhanced predictions
            logger.info("Applying cross-source fusion analysis...")
            enhanced_predictions = await self._apply_fusion_analysis(basic_predictions)
            
            # Step 4: Filter and rank
            filtered = self._filter_predictions(enhanced_predictions)
            
            logger.info(f"Generated {len(filtered)} trend predictions")
            
            return filtered
    
    async def _discover_trends(self, seed_terms: List[str], limit: int) -> List[str]:
        """Discover new trending terms from all sources"""
        discovered = set()
        
        # Parallel discovery from all sources
        discovery_tasks = []
        for source in self.sources:
            task = source.discover_trends(seed_terms, limit=50)
            discovery_tasks.append(task)
        
        results = await asyncio.gather(*discovery_tasks, return_exceptions=True)
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Discovery error in {self.sources[i].name}: {result}")
            elif result:
                discovered.update(result)
        
        # Clean and validate discovered terms
        valid_terms = []
        for term in discovered:
            if self._is_valid_term(term) and term not in seed_terms:
                valid_terms.append(term)
        
        # Sort by relevance (could be enhanced with scoring)
        valid_terms.sort()
        
        return valid_terms[:limit]
    
    async def _fetch_all_signals(self, terms: List[str]) -> Dict[str, List[TrendSignal]]:
        """Fetch signals from all sources for all terms"""
        signals_by_term = defaultdict(list)
        
        # Create tasks for parallel fetching
        fetch_tasks = []
        for source in self.sources:
            # Batch terms for each source
            task = self._fetch_source_signals(source, terms)
            fetch_tasks.append(task)
        
        # Execute all tasks
        with PerformanceTimer(f"Fetching signals for {len(terms)} terms"):
            results = await asyncio.gather(*fetch_tasks, return_exceptions=True)
        
        # Aggregate results
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Fetch error in {self.sources[i].name}: {result}")
            elif result:
                for term, signals in result.items():
                    signals_by_term[term].extend(signals)
        
        # Log statistics
        total_signals = sum(len(signals) for signals in signals_by_term.values())
        logger.info(f"Fetched {total_signals} signals for {len(signals_by_term)} terms")
        
        return dict(signals_by_term)
    
    async def _fetch_source_signals(self, source: TrendSource, terms: List[str]) -> Dict[str, List[TrendSignal]]:
        """Fetch signals from a single source"""
        try:
            # Fetch in batches to avoid overwhelming the source
            batch_size = 10
            all_signals = []
            
            for i in range(0, len(terms), batch_size):
                batch = terms[i:i + batch_size]
                signals = await source.fetch_signals(batch)
                all_signals.extend(signals)
                
                # Small delay between batches
                if i + batch_size < len(terms):
                    await asyncio.sleep(0.5)
            
            # Group by term
            signals_by_term = defaultdict(list)
            for signal in all_signals:
                signals_by_term[signal.term].append(signal)
            
            return dict(signals_by_term)
        
        except Exception as e:
            logger.error(f"Error fetching from {source.name}: {e}")
            return {}
    
    def _filter_predictions(self, predictions: List[TrendPrediction]) -> List[TrendPrediction]:
        """Filter predictions based on quality criteria"""
        filtered = []
        
        for pred in predictions:
            # Skip if insufficient data
            if len(pred.signals) < 2:
                continue
            
            # Skip if confidence too low
            if pred.confidence < 0.3:
                continue
            
            # Skip if no growth potential
            if pred.growth_potential < 0.1:
                continue
            
            # Skip if already saturated
            if pred.current_momentum > 0.9:
                continue
            
            filtered.append(pred)
        
        # Sort by investment score
        filtered.sort(key=lambda p: p.investment_score, reverse=True)
        
        return filtered
    
    def _is_valid_term(self, term: str) -> bool:
        """Validate if a term is suitable for domain names"""
        if not term or len(term) < 3 or len(term) > 20:
            return False
        
        # Must be alphanumeric (with hyphens allowed)
        import re
        if not re.match(r'^[a-z0-9][a-z0-9-]*[a-z0-9]$', term.lower()):
            return False
        
        # Avoid common words
        common_words = {
            "the", "and", "for", "with", "from", "that", "this", "your",
            "about", "have", "more", "some", "would", "could", "should"
        }
        
        if term.lower() in common_words:
            return False
        
        return True
    
    async def get_trend_details(self, term: str) -> Optional[TrendPrediction]:
        """Get detailed trend analysis for a specific term"""
        signals_by_term = await self._fetch_all_signals([term])
        
        if term not in signals_by_term or not signals_by_term[term]:
            return None
        
        predictions = self.predictor.predict_trends({term: signals_by_term[term]})
        
        return predictions[0] if predictions else None
    
    async def monitor_trends(self, 
                           terms: List[str],
                           interval_seconds: int = 3600,
                           callback=None):
        """Monitor trends continuously"""
        logger.info(f"Starting trend monitoring for {len(terms)} terms every {interval_seconds}s")
        
        while True:
            try:
                # Analyze current trends
                predictions = await self.analyze_trends(terms, discover_new=False)
                
                # Find significant changes
                changes = self._detect_significant_changes(predictions)
                
                if changes and callback:
                    await callback(changes)
                
                # Store current state for comparison
                self._cache["last_predictions"] = {p.term: p for p in predictions}
                
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
            
            # Wait for next iteration
            await asyncio.sleep(interval_seconds)
    
    def _detect_significant_changes(self, 
                                   current: List[TrendPrediction]) -> List[Dict[str, any]]:
        """Detect significant changes from last check"""
        last = self._cache.get("last_predictions", {})
        changes = []
        
        for pred in current:
            if pred.term in last:
                last_pred = last[pred.term]
                
                # Check for significant momentum change
                momentum_change = pred.current_momentum - last_pred.current_momentum
                if abs(momentum_change) > 0.1:
                    changes.append({
                        "term": pred.term,
                        "type": "momentum_change",
                        "old_momentum": last_pred.current_momentum,
                        "new_momentum": pred.current_momentum,
                        "change": momentum_change,
                        "prediction": pred
                    })
                
                # Check for prediction change
                prediction_change = pred.predicted_momentum - last_pred.predicted_momentum
                if abs(prediction_change) > 0.15:
                    changes.append({
                        "term": pred.term,
                        "type": "prediction_change",
                        "old_prediction": last_pred.predicted_momentum,
                        "new_prediction": pred.predicted_momentum,
                        "change": prediction_change,
                        "prediction": pred
                    })
            
            else:
                # New trending term
                if pred.current_momentum > 0.3:
                    changes.append({
                        "term": pred.term,
                        "type": "new_trend",
                        "momentum": pred.current_momentum,
                        "prediction": pred
                    })
        
        return changes
    
    def get_trend_summary(self, predictions: List[TrendPrediction]) -> Dict[str, any]:
        """Generate summary statistics for trends"""
        if not predictions:
            return {}
        
        summary = {
            "total_trends": len(predictions),
            "avg_current_momentum": sum(p.current_momentum for p in predictions) / len(predictions),
            "avg_predicted_momentum": sum(p.predicted_momentum for p in predictions) / len(predictions),
            "avg_confidence": sum(p.confidence for p in predictions) / len(predictions),
            "high_growth_opportunities": len([p for p in predictions if p.growth_potential > 0.5]),
            "emerging_trends": len([p for p in predictions if p.current_momentum < 0.3]),
            "hot_trends": len([p for p in predictions if p.current_momentum > 0.7]),
            "top_industries": self._get_top_industries(predictions),
            "top_sources": self._get_top_sources(predictions)
        }
        
        return summary
    
    def _get_top_industries(self, predictions: List[TrendPrediction]) -> List[Tuple[str, int]]:
        """Get most common industries from predictions"""
        industry_counts = defaultdict(int)
        
        for pred in predictions:
            industries = pred.metadata.get("industries", ["general_tech"])
            for industry in industries:
                industry_counts[industry] += 1
        
        # Sort by count
        sorted_industries = sorted(industry_counts.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_industries[:5]
    
    def _get_top_sources(self, predictions: List[TrendPrediction]) -> List[Tuple[str, int]]:
        """Get most active sources"""
        source_counts = defaultdict(int)
        
        for pred in predictions:
            for signal in pred.signals:
                source_counts[signal.source] += 1
        
        # Sort by count
        sorted_sources = sorted(source_counts.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_sources
    
    async def _apply_fusion_analysis(self, 
                                   basic_predictions: List[TrendPrediction]) -> List[TrendPrediction]:
        """Apply fusion analysis to enhance predictions"""
        # Convert predictions to dict format for fusion
        prediction_dict = {pred.term: pred for pred in basic_predictions}
        
        # Apply fusion analysis
        enhanced_dict = await self.fusion_engine.analyze_all_sources(prediction_dict)
        
        # Convert back to list
        enhanced_predictions = list(enhanced_dict.values())
        
        # Sort by investment score
        enhanced_predictions.sort(key=lambda p: p.investment_score, reverse=True)
        
        return enhanced_predictions