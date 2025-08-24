"""News RSS feed scraper for tech trends"""

import asyncio
import feedparser
import time
from datetime import datetime, timedelta
from typing import Dict, List
from collections import Counter
from loguru import logger

from .base import BaseScraper


class NewsRSSScraper(BaseScraper):
    """Scrape tech news from RSS feeds"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.rss_feeds = {
            'techcrunch': 'https://techcrunch.com/feed/',
            'verge': 'https://www.theverge.com/rss/index.xml',
            'arstechnica': 'http://feeds.arstechnica.com/arstechnica/index',
            'wired': 'https://www.wired.com/feed/rss',
            'venturebeat': 'https://venturebeat.com/feed/',
            'hackernews': 'https://news.ycombinator.com/rss',
            'producthunt': 'https://www.producthunt.com/feed',
            'theinformation': 'https://www.theinformation.com/feed',
            'stratechery': 'https://stratechery.com/feed/',
            'techmeme': 'https://www.techmeme.com/feed.xml',
            'mit_tech': 'https://www.technologyreview.com/feed/',
            'ieee': 'https://spectrum.ieee.org/rss',
            'slashdot': 'http://rss.slashdot.org/Slashdot/slashdotMain',
            'engadget': 'https://www.engadget.com/rss.xml',
            'thenextweb': 'https://thenextweb.com/feed',
            'techradar': 'https://www.techradar.com/rss',
            'zdnet': 'https://www.zdnet.com/news/rss.xml',
            'bleepingcomputer': 'https://www.bleepingcomputer.com/feed/',
            'apnews_tech': 'https://feeds.apnews.com/rss/technology',
            'reuters_tech': 'https://www.reutersagency.com/feed/?taxonomy=best-sectors&post_type=best'
        }
    
    async def scrape(self) -> List[Dict[str, any]]:
        """Scrape all RSS feeds"""
        all_articles = []
        
        # Fetch feeds concurrently
        tasks = []
        for source, url in self.rss_feeds.items():
            tasks.append(self._fetch_feed(source, url))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if isinstance(result, list):
                all_articles.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Feed error: {result}")
        
        # Analyze articles for trends
        trends = self._analyze_news_trends(all_articles)
        
        return trends
    
    async def _fetch_feed(self, source: str, url: str) -> List[Dict]:
        """Fetch and parse a single RSS feed"""
        try:
            # Use feedparser which handles RSS/Atom parsing
            feed = await asyncio.get_event_loop().run_in_executor(
                None, feedparser.parse, url
            )
            
            articles = []
            
            # Parse entries from last 48 hours
            cutoff_date = datetime.now() - timedelta(hours=48)
            
            for entry in feed.entries[:50]:  # Latest 50 articles
                try:
                    # Parse publication date
                    pub_date = None
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        pub_date = datetime.fromtimestamp(
                            time.mktime(entry.published_parsed)
                        )
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        pub_date = datetime.fromtimestamp(
                            time.mktime(entry.updated_parsed)
                        )
                    else:
                        pub_date = None
                    
                    # Skip old articles
                    if pub_date and pub_date < cutoff_date:
                        continue
                    
                    # Extract article data
                    title = entry.get('title', '')
                    summary = entry.get('summary', '')
                    tags = [tag.term for tag in entry.get('tags', [])]
                    
                    # Extract text content
                    text = f"{title} {summary}"
                    
                    articles.append({
                        'source': source,
                        'title': title,
                        'summary': summary[:500],
                        'tags': tags,
                        'published': pub_date.isoformat() if pub_date else None,
                        'keywords': self.extract_keywords(text)
                    })
                    
                except Exception as e:
                    logger.debug(f"Error parsing entry: {e}")
            
            return articles
            
        except Exception as e:
            logger.error(f"Error fetching {source} feed: {e}")
            return []
    
    def _analyze_news_trends(self, articles: List[Dict]) -> List[Dict]:
        """Analyze news articles for emerging trends"""
        # Track various signals
        keyword_counter = Counter()
        phrase_counter = Counter()
        tag_counter = Counter()
        source_keyword_map = {}
        
        # Tech-specific terms to track
        tech_terms = {
            'ai', 'artificial intelligence', 'machine learning', 'deep learning',
            'blockchain', 'cryptocurrency', 'bitcoin', 'ethereum', 'web3',
            'metaverse', 'vr', 'ar', 'augmented reality', 'virtual reality',
            'quantum computing', 'quantum', 'qubit',
            '5g', '6g', 'edge computing', 'iot', 'internet of things',
            'autonomous', 'self-driving', 'robotics', 'automation',
            'cybersecurity', 'ransomware', 'zero trust', 'encryption',
            'cloud', 'serverless', 'kubernetes', 'microservices',
            'fintech', 'defi', 'nft', 'dao', 'smart contract',
            'biotech', 'crispr', 'gene editing', 'mrna',
            'climate tech', 'renewable', 'sustainability', 'carbon capture',
            'space tech', 'satellite', 'spacex', 'asteroid mining',
            'brain computer', 'neuralink', 'bci',
            'synthetic biology', 'lab grown', 'cellular agriculture'
        }
        
        for article in articles:
            # Count keywords
            for keyword in article['keywords']:
                if len(keyword) > 3:
                    keyword_counter[keyword] += 1
                    
                    # Track which sources mention this keyword
                    if keyword not in source_keyword_map:
                        source_keyword_map[keyword] = set()
                    source_keyword_map[keyword].add(article['source'])
            
            # Count tags
            for tag in article['tags']:
                tag_counter[tag.lower()] += 1
            
            # Extract tech-specific phrases
            text_lower = f"{article['title']} {article['summary']}".lower()
            for term in tech_terms:
                if term in text_lower:
                    phrase_counter[term] += 1
        
        # Build trend list
        trends = []
        
        # Keywords mentioned across multiple sources (high confidence)
        for keyword, sources in source_keyword_map.items():
            if len(sources) >= 3:  # Mentioned by 3+ sources
                count = keyword_counter[keyword]
                trends.append({
                    'term': keyword,
                    'type': 'cross_source_keyword',
                    'frequency': count,
                    'source_count': len(sources),
                    'sources': list(sources),
                    'trend_score': len(sources) / len(self.rss_feeds),
                    'confidence': 'high',
                    'keywords': [keyword]
                })
        
        # High-frequency tech phrases
        for phrase, count in phrase_counter.most_common(30):
            if count >= 5:  # Mentioned 5+ times
                trends.append({
                    'term': phrase,
                    'type': 'tech_phrase',
                    'frequency': count,
                    'trend_score': count / len(articles) if articles else 0,
                    'confidence': 'medium',
                    'keywords': phrase.split()
                })
        
        # Trending tags
        for tag, count in tag_counter.most_common(20):
            if count >= 3:
                trends.append({
                    'term': tag,
                    'type': 'news_tag',
                    'frequency': count,
                    'trend_score': count / len(articles) if articles else 0,
                    'confidence': 'medium',
                    'keywords': [tag]
                })
        
        # Emerging keywords (high frequency, not common tech terms)
        for keyword, count in keyword_counter.most_common(50):
            if (count >= 10 and 
                keyword not in phrase_counter and
                keyword not in ['tech', 'technology', 'company', 'new', 'data']):
                
                trends.append({
                    'term': keyword,
                    'type': 'emerging_keyword',
                    'frequency': count,
                    'source_count': len(source_keyword_map.get(keyword, [])),
                    'trend_score': count / len(articles) if articles else 0,
                    'confidence': 'low',
                    'keywords': [keyword]
                })
        
        # Sort by trend score and confidence
        confidence_weights = {'high': 3, 'medium': 2, 'low': 1}
        trends.sort(
            key=lambda x: (
                confidence_weights.get(x.get('confidence', 'low'), 1),
                x['trend_score']
            ),
            reverse=True
        )
        
        return trends[:100]  # Top 100 trends