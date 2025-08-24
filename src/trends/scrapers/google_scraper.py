"""Google autocomplete and related searches scraper"""

import asyncio
import json
import urllib.parse
from typing import Dict, List
from collections import Counter
from loguru import logger

from .base import BaseScraper


class GoogleAutocompleteScraper(BaseScraper):
    """Scrape Google autocomplete suggestions and related searches"""
    
    def __init__(self, **kwargs):
        super().__init__(rate_limit=2.0, **kwargs)  # Respectful rate limit
        
        # Seed keywords for tech trends
        self.seed_keywords = [
            "ai", "artificial intelligence", "machine learning",
            "blockchain", "crypto", "web3", "defi", "nft",
            "metaverse", "virtual reality", "augmented reality",
            "quantum computing", "edge computing", "5g",
            "cybersecurity", "zero trust", "ransomware",
            "automation", "robotics", "autonomous",
            "biotech", "gene editing", "synthetic biology",
            "climate tech", "renewable energy", "carbon capture",
            "space tech", "satellite", "asteroid mining",
            "fintech", "digital banking", "payment",
            "healthtech", "telemedicine", "digital health",
            "edtech", "online learning", "skill training",
            "proptech", "smart home", "iot",
            "agtech", "vertical farming", "food tech"
        ]
        
        # Prefixes for discovering new terms
        self.prefixes = [
            "how to", "what is", "best", "top", "new",
            "future of", "next", "emerging", "latest"
        ]
        
        # Suffixes for compound discoveries
        self.suffixes = [
            "software", "platform", "app", "tool", "technology",
            "startup", "company", "solution", "system", "framework"
        ]
    
    async def scrape(self) -> List[Dict[str, any]]:
        """Scrape Google autocomplete and related data"""
        all_suggestions = []
        
        # Get autocomplete for seed keywords
        for keyword in self.seed_keywords:
            try:
                suggestions = await self._get_autocomplete(keyword)
                all_suggestions.extend(suggestions)
                
                # Also try with prefixes
                for prefix in self.prefixes[:3]:  # Top 3 prefixes
                    query = f"{prefix} {keyword}"
                    suggestions = await self._get_autocomplete(query)
                    all_suggestions.extend(suggestions)
                
                # Try with suffixes
                for suffix in self.suffixes[:2]:  # Top 2 suffixes
                    query = f"{keyword} {suffix}"
                    suggestions = await self._get_autocomplete(query)
                    all_suggestions.extend(suggestions)
                    
            except Exception as e:
                logger.error(f"Error getting suggestions for {keyword}: {e}")
        
        # Get trending searches
        trending = await self._get_trending_searches()
        all_suggestions.extend(trending)
        
        # Analyze suggestions for trends
        trends = self._analyze_suggestions(all_suggestions)
        
        return trends
    
    async def _get_autocomplete(self, query: str) -> List[Dict]:
        """Get autocomplete suggestions for a query"""
        suggestions = []
        
        # Google autocomplete API endpoint (public, no key needed)
        encoded_query = urllib.parse.quote(query)
        url = f"https://suggestqueries.google.com/complete/search?client=firefox&q={encoded_query}"
        
        try:
            response = await self.fetch(url)
            data = json.loads(response)
            
            if len(data) > 1 and isinstance(data[1], list):
                for suggestion in data[1]:
                    if suggestion and suggestion != query:
                        suggestions.append({
                            'query': query,
                            'suggestion': suggestion,
                            'type': 'autocomplete',
                            'source': 'google',
                            'keywords': self.extract_keywords(suggestion)
                        })
                        
        except Exception as e:
            logger.debug(f"Error fetching autocomplete for '{query}': {e}")
        
        return suggestions
    
    async def _get_trending_searches(self) -> List[Dict]:
        """Get trending searches from Google Trends"""
        trending = []
        
        # Google Trends RSS feeds (public)
        trend_feeds = [
            "https://trends.google.com/trends/trendingsearches/daily/rss?geo=US",
            "https://trends.google.com/trends/trendingsearches/daily/rss?geo=GB",
            "https://trends.google.com/trends/trendingsearches/daily/rss?geo=CA"
        ]
        
        for feed_url in trend_feeds:
            try:
                # Parse RSS feed
                import feedparser
                feed = await asyncio.get_event_loop().run_in_executor(
                    None, feedparser.parse, feed_url
                )
                
                for entry in feed.entries[:20]:
                    title = entry.get('title', '').lower()
                    
                    # Filter for tech-related trends
                    if self._is_tech_related(title):
                        trending.append({
                            'suggestion': title,
                            'type': 'trending',
                            'source': 'google_trends',
                            'keywords': self.extract_keywords(title)
                        })
                        
            except Exception as e:
                logger.debug(f"Error fetching trends: {e}")
        
        return trending
    
    def _is_tech_related(self, text: str) -> bool:
        """Check if text is tech-related"""
        tech_indicators = [
            'tech', 'app', 'software', 'ai', 'crypto', 'digital',
            'online', 'cyber', 'data', 'cloud', 'startup', 'platform',
            'robot', 'automat', 'virtual', 'smart', 'quantum',
            'blockchain', 'metaverse', 'nft', 'defi', 'fintech'
        ]
        
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in tech_indicators)
    
    def _analyze_suggestions(self, suggestions: List[Dict]) -> List[Dict]:
        """Analyze suggestions for trends"""
        # Count patterns
        suggestion_counter = Counter()
        keyword_counter = Counter()
        new_terms = []
        compound_terms = []
        
        for item in suggestions:
            suggestion = item.get('suggestion', '')
            
            # Count full suggestions
            suggestion_counter[suggestion] += 1
            
            # Count keywords
            for keyword in item.get('keywords', []):
                if len(keyword) > 3:
                    keyword_counter[keyword] += 1
            
            # Identify new compound terms
            words = suggestion.split()
            if len(words) == 2 and all(len(w) > 2 for w in words):
                compound = suggestion.lower()
                if compound not in self.seed_keywords:
                    compound_terms.append(compound)
            
            # Identify emerging terms
            if item.get('type') == 'autocomplete':
                query = item.get('query', '')
                if suggestion.startswith(query):
                    # Extract the new part
                    new_part = suggestion[len(query):].strip()
                    if new_part and len(new_part) > 3:
                        new_terms.append(new_part)
        
        # Build trends list
        trends = []
        
        # High-frequency suggestions
        for suggestion, count in suggestion_counter.most_common(50):
            if count >= 2:  # Appeared in multiple contexts
                trends.append({
                    'term': suggestion,
                    'type': 'google_suggestion',
                    'frequency': count,
                    'source': 'google_autocomplete',
                    'trend_score': min(count / 10, 1.0),  # Normalize
                    'keywords': self.extract_keywords(suggestion)
                })
        
        # Emerging keywords
        for keyword, count in keyword_counter.most_common(30):
            if count >= 5 and keyword not in self.seed_keywords:
                trends.append({
                    'term': keyword,
                    'type': 'emerging_keyword',
                    'frequency': count,
                    'source': 'google_autocomplete',
                    'trend_score': min(count / 20, 1.0),
                    'keywords': [keyword]
                })
        
        # New compound terms
        compound_counter = Counter(compound_terms)
        for compound, count in compound_counter.most_common(20):
            if count >= 2:
                trends.append({
                    'term': compound,
                    'type': 'compound_term',
                    'frequency': count,
                    'source': 'google_autocomplete',
                    'trend_score': 0.7,  # High score for new compounds
                    'keywords': compound.split()
                })
        
        # Trending suffixes (e.g., "X app", "Y platform")
        suffix_patterns = self._extract_suffix_patterns(suggestions)
        for pattern in suffix_patterns:
            trends.append({
                'term': pattern['pattern'],
                'type': 'search_pattern',
                'frequency': pattern['count'],
                'source': 'google_autocomplete',
                'trend_score': min(pattern['count'] / 10, 1.0),
                'keywords': pattern['keywords'],
                'examples': pattern['examples'][:5]
            })
        
        return trends
    
    def _extract_suffix_patterns(self, suggestions: List[Dict]) -> List[Dict]:
        """Extract common suffix patterns"""
        suffix_counter = Counter()
        suffix_examples = {}
        
        for item in suggestions:
            suggestion = item.get('suggestion', '')
            words = suggestion.split()
            
            if len(words) >= 2:
                # Check last word
                suffix = words[-1].lower()
                if suffix in self.suffixes:
                    prefix = ' '.join(words[:-1])
                    suffix_counter[suffix] += 1
                    
                    if suffix not in suffix_examples:
                        suffix_examples[suffix] = []
                    suffix_examples[suffix].append(prefix)
        
        # Build pattern list
        patterns = []
        for suffix, count in suffix_counter.most_common(10):
            if count >= 3:
                patterns.append({
                    'pattern': f"X {suffix}",
                    'count': count,
                    'keywords': [suffix],
                    'examples': list(set(suffix_examples[suffix]))[:10]
                })
        
        return patterns