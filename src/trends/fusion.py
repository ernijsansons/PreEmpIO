"""Enhanced trend fusion with cross-source correlation"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple
from collections import Counter, defaultdict
import numpy as np
from loguru import logger

from .base import TrendPrediction
from .scrapers import (
    TwitterTrendScraper, LinkedInJobScraper, NewsRSSScraper,
    WikipediaChangeScraper, GoogleAutocompleteScraper
)


class TrendFusionEngine:
    """Fuses trends from multiple sources for high-confidence predictions"""
    
    def __init__(self):
        self.scrapers = {
            'twitter': TwitterTrendScraper(),
            'linkedin': LinkedInJobScraper(),
            'news': NewsRSSScraper(),
            'wikipedia': WikipediaChangeScraper(),
            'google': GoogleAutocompleteScraper()
        }
        
        # Source weights for confidence calculation
        self.source_weights = {
            'github': 1.0,  # Existing source
            'hackernews': 0.9,  # Existing source
            'reddit': 0.8,  # Existing source
            'twitter': 0.8,
            'linkedin': 0.9,
            'news': 0.7,
            'wikipedia': 0.6,
            'google': 0.8
        }
        
        # Minimum sources for high confidence
        self.min_sources_high_confidence = 4
        self.min_sources_medium_confidence = 2
    
    async def analyze_all_sources(self, 
                                 existing_trends: Dict[str, TrendPrediction]) -> Dict[str, TrendPrediction]:
        """Analyze trends from all sources including scrapers"""
        # Gather data from all scrapers
        scraper_data = await self._gather_scraper_data()
        
        # Merge with existing trends
        all_trends = self._merge_trends(existing_trends, scraper_data)
        
        # Cross-source correlation
        correlated_trends = self._correlate_sources(all_trends)
        
        # Calculate confidence scores
        final_trends = self._calculate_confidence(correlated_trends)
        
        # Detect trend cascades
        cascade_trends = self._detect_cascades(final_trends)
        
        # Apply ML predictions
        predicted_trends = self._apply_predictions(cascade_trends)
        
        return predicted_trends
    
    async def _gather_scraper_data(self) -> Dict[str, List[Dict]]:
        """Gather data from all scrapers concurrently"""
        results = {}
        
        for name, scraper in self.scrapers.items():
            try:
                async with scraper as scraper_session:
                    results[name] = await self._scrape_source(name, scraper_session)
            except Exception as e:
                logger.error(f"Error scraping {name}: {e}")
                results[name] = []
        
        return results
    
    async def _scrape_source(self, name: str, scraper) -> List[Dict]:
        """Scrape a single source"""
        try:
            data = await scraper.scrape()
            logger.info(f"Scraped {len(data)} trends from {name}")
            return data
        except Exception as e:
            logger.error(f"Error in {name} scraper: {e}")
            return []
    
    def _merge_trends(self, 
                     existing: Dict[str, TrendPrediction],
                     scraper_data: Dict[str, List[Dict]]) -> Dict[str, Dict]:
        """Merge existing trends with scraper data"""
        merged = defaultdict(lambda: {
            'terms': set(),
            'sources': defaultdict(dict),
            'keywords': set(),
            'first_seen': datetime.now(),
            'last_seen': datetime.now()
        })
        
        # Add existing trends
        for term, prediction in existing.items():
            merged[term.lower()]['terms'].add(term)
            merged[term.lower()]['sources']['existing'] = {
                'score': prediction.investment_score,
                'momentum': prediction.current_momentum,
                'growth': prediction.growth_potential
            }
            merged[term.lower()]['prediction'] = prediction
        
        # Add scraper data
        for source, trends in scraper_data.items():
            for trend in trends:
                term = trend.get('term', '').lower()
                if not term:
                    continue
                
                merged[term]['terms'].add(trend.get('term', term))
                merged[term]['sources'][source] = {
                    'frequency': trend.get('frequency', 1),
                    'score': trend.get('trend_score', 0.5),
                    'type': trend.get('type', 'unknown'),
                    'confidence': trend.get('confidence', 'low')
                }
                
                # Add keywords
                keywords = trend.get('keywords', [])
                merged[term]['keywords'].update(keywords)
                
                # Update timestamps
                if trend.get('created'):
                    try:
                        created = datetime.fromisoformat(trend['created'])
                        merged[term]['first_seen'] = min(merged[term]['first_seen'], created)
                    except:
                        pass
        
        return dict(merged)
    
    def _correlate_sources(self, trends: Dict[str, Dict]) -> Dict[str, Dict]:
        """Correlate trends across sources"""
        for term, data in trends.items():
            sources = data['sources']
            source_count = len(sources)
            
            # Calculate cross-source score
            if source_count >= self.min_sources_high_confidence:
                data['correlation_strength'] = 'high'
                data['correlation_score'] = min(source_count / 5, 1.0)
            elif source_count >= self.min_sources_medium_confidence:
                data['correlation_strength'] = 'medium'
                data['correlation_score'] = source_count / 5
            else:
                data['correlation_strength'] = 'low'
                data['correlation_score'] = source_count / 10
            
            # Identify source patterns
            source_types = set()
            for source, info in sources.items():
                if source in ['twitter', 'reddit', 'news']:
                    source_types.add('social')
                elif source in ['github', 'linkedin', 'hackernews']:
                    source_types.add('tech')
                elif source in ['wikipedia', 'google']:
                    source_types.add('search')
            
            data['source_diversity'] = len(source_types) / 3  # Max 3 types
            
            # Calculate weighted score
            weighted_score = 0
            weight_sum = 0
            
            for source, info in sources.items():
                weight = self.source_weights.get(source, 0.5)
                score = info.get('score', 0.5)
                weighted_score += score * weight
                weight_sum += weight
            
            data['weighted_score'] = weighted_score / weight_sum if weight_sum > 0 else 0
        
        return trends
    
    def _calculate_confidence(self, trends: Dict[str, Dict]) -> Dict[str, Dict]:
        """Calculate confidence scores for trends"""
        for term, data in trends.items():
            # Base confidence from correlation
            confidence = data.get('correlation_score', 0.1)
            
            # Boost for source diversity
            confidence *= (1 + data.get('source_diversity', 0))
            
            # Boost for high-quality sources
            quality_sources = ['github', 'linkedin', 'hackernews']
            quality_count = sum(1 for s in data['sources'] if s in quality_sources)
            confidence *= (1 + quality_count * 0.1)
            
            # Boost for consistent signals
            scores = [info.get('score', 0) for info in data['sources'].values()]
            if scores:
                score_variance = np.var(scores)
                if score_variance < 0.1:  # Consistent scores
                    confidence *= 1.2
            
            # Cap at 1.0
            data['confidence_score'] = min(confidence, 1.0)
            
            # Determine confidence level
            if data['confidence_score'] >= 0.8:
                data['confidence_level'] = 'very_high'
            elif data['confidence_score'] >= 0.6:
                data['confidence_level'] = 'high'
            elif data['confidence_score'] >= 0.4:
                data['confidence_level'] = 'medium'
            else:
                data['confidence_level'] = 'low'
        
        return trends
    
    def _detect_cascades(self, trends: Dict[str, Dict]) -> Dict[str, Dict]:
        """Detect trend cascades and relationships"""
        # Build keyword graph
        keyword_graph = defaultdict(set)
        
        for term, data in trends.items():
            keywords = data.get('keywords', set())
            for keyword in keywords:
                if keyword != term and len(keyword) > 3:
                    keyword_graph[keyword].add(term)
        
        # Detect cascades
        for term, data in trends.items():
            related_trends = set()
            
            # Find trends sharing keywords
            for keyword in data.get('keywords', set()):
                related_trends.update(keyword_graph.get(keyword, set()))
            
            # Remove self
            related_trends.discard(term)
            
            if related_trends:
                data['cascade_potential'] = len(related_trends) / 10
                data['related_trends'] = list(related_trends)[:5]
                
                # Check if this is a parent or child trend
                if data.get('confidence_score', 0) > 0.7:
                    data['cascade_role'] = 'parent'
                else:
                    data['cascade_role'] = 'child'
            else:
                data['cascade_potential'] = 0
                data['cascade_role'] = 'isolated'
        
        return trends
    
    def _apply_predictions(self, trends: Dict[str, Dict]) -> Dict[str, TrendPrediction]:
        """Apply ML predictions to trends"""
        predictions = {}
        
        for term, data in trends.items():
            # Use existing prediction if available
            if 'prediction' in data:
                prediction = data['prediction']
            else:
                # Create new prediction
                prediction = TrendPrediction(
                    term=term,
                    current_momentum=data.get('weighted_score', 0.5),
                    predicted_momentum=0,  # Will be calculated
                    confidence=data.get('confidence_score', 0.5),
                    signals=[],  # Empty signals list
                    metadata={
                        'sources': list(data['sources'].keys()),
                        'keywords': list(data.get('keywords', set()))[:10],
                        'first_seen': data['first_seen'].isoformat(),
                        'correlation_strength': data.get('correlation_strength', 'low')
                    }
                )
            
            # Calculate predicted momentum
            current = prediction.current_momentum
            
            # Boost prediction based on signals
            boost = 0
            
            # High correlation boost
            if data.get('correlation_strength') == 'high':
                boost += 0.2
            elif data.get('correlation_strength') == 'medium':
                boost += 0.1
            
            # Cascade potential boost
            boost += data.get('cascade_potential', 0) * 0.1
            
            # New concept boost (Wikipedia new article, etc.)
            if any(info.get('type') == 'new_article' for info in data['sources'].values()):
                boost += 0.15
            
            # Job market signal
            if 'linkedin' in data['sources']:
                boost += 0.1
            
            prediction.predicted_momentum = min(current + boost, 1.0)
            
            # Calculate growth potential
            if current < 0.3 and prediction.predicted_momentum > 0.5:
                prediction.growth_potential = 0.8  # High growth
            elif current < 0.5 and prediction.predicted_momentum > 0.7:
                prediction.growth_potential = 0.6  # Medium growth
            else:
                # Avoid division by zero
                if current >= 1.0:
                    prediction.growth_potential = 0.0
                else:
                    prediction.growth_potential = (prediction.predicted_momentum - current) / (1 - current)
            
            # Calculate investment score
            prediction.investment_score = (
                prediction.growth_potential * 0.4 +
                prediction.confidence * 0.3 +
                data.get('source_diversity', 0.5) * 0.2 +
                data.get('cascade_potential', 0) * 0.1
            ) * 100
            
            predictions[term] = prediction
        
        return predictions