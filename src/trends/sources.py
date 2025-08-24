"""Trend data source implementations"""

import asyncio
import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Tuple

import aiohttp
import feedparser
import pandas as pd
from bs4 import BeautifulSoup
from loguru import logger

from ..config import settings
from ..utils import AsyncNetworkClient, cached, PerformanceTimer
from .base import TrendSignal, TrendSource

# Try to import optional dependencies
try:
    from pytrends.request import TrendReq
    HAS_PYTRENDS = True
except ImportError:
    HAS_PYTRENDS = False
    logger.warning("pytrends not available, Google Trends will use fallback data")


class GitHubTrendSource(TrendSource):
    """GitHub trending repositories and topics"""
    
    def __init__(self):
        super().__init__("GitHub", weight=1.2)
        self.base_url = "https://api.github.com"
        self.headers = {}
        if settings.github_token:
            self.headers["Authorization"] = f"token {settings.github_token}"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Search GitHub for repository signals"""
        signals = []
        
        async with AsyncNetworkClient() as client:
            for term in terms:
                try:
                    # Search repositories
                    url = f"{self.base_url}/search/repositories"
                    params = {
                        "q": term,
                        "sort": "updated",
                        "order": "desc",
                        "per_page": 30
                    }
                    
                    data = await client.get(url, params=params, headers=self.headers)
                    if not data:
                        continue
                    
                    # Calculate momentum based on stars and recent activity
                    total_stars = sum(repo.get("stargazers_count", 0) for repo in data.get("items", []))
                    recent_repos = [
                        repo for repo in data.get("items", [])
                        if self._is_recent(repo.get("updated_at"))
                    ]
                    
                    # Normalize score based on activity
                    raw_score = len(recent_repos) * 10 + min(total_stars / 100, 50)
                    score = self.normalize_score(raw_score, 0, 100)
                    
                    signal = TrendSignal(
                        term=term,
                        score=score,
                        source=self.name,
                        timestamp=datetime.utcnow(),
                        metadata={
                            "total_repos": data.get("total_count", 0),
                            "total_stars": total_stars,
                            "recent_repos": len(recent_repos),
                            "top_repo": data.get("items", [{}])[0].get("full_name") if data.get("items") else None
                        }
                    )
                    signals.append(signal)
                    
                except Exception as e:
                    self.log_error(e, f"fetching {term}")
        
        self.log_success(len(signals))
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending topics from GitHub"""
        discovered = set()
        
        async with AsyncNetworkClient() as client:
            # Get trending developers and their projects
            for language in ["", "python", "javascript", "typescript", "go", "rust"]:
                try:
                    url = f"https://github-trending-api.waningflow.com/repositories"
                    params = {"language": language, "since": "weekly"}
                    
                    data = await client.get(url, params=params)
                    if data:
                        for repo in data[:20]:
                            # Extract keywords from repo names and descriptions
                            keywords = self._extract_keywords(
                                f"{repo.get('repo', '')} {repo.get('desc', '')}"
                            )
                            discovered.update(keywords)
                
                except Exception as e:
                    self.log_error(e, f"discovering {language} trends")
            
            # Search for topics related to seed terms
            for term in seed_terms:
                try:
                    url = f"{self.base_url}/search/topics"
                    params = {"q": term, "per_page": 20}
                    
                    data = await client.get(url, params=params, headers=self.headers)
                    if data:
                        for topic in data.get("items", []):
                            discovered.add(topic.get("name", "").lower())
                            discovered.update(topic.get("aliases", []))
                
                except Exception as e:
                    self.log_error(e, f"discovering topics for {term}")
        
        # Filter and clean
        cleaned = [
            term for term in discovered 
            if len(term) > 2 and term not in seed_terms and self._is_valid_term(term)
        ]
        
        self.log_success(len(cleaned), "discovery")
        return cleaned[:limit]
    
    def _is_recent(self, date_str: str, days: int = 30) -> bool:
        """Check if date is within recent days"""
        if not date_str:
            return False
        try:
            date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
            return (datetime.utcnow() - date).days <= days
        except:
            return False
    
    def _extract_keywords(self, text: str) -> Set[str]:
        """Extract relevant keywords from text"""
        # Simple keyword extraction - can be enhanced with NLP
        words = re.findall(r'\b[a-z][a-z0-9]{2,}\b', text.lower())
        
        # Filter common words and programming terms
        stopwords = {"the", "and", "for", "with", "from", "that", "this", "your", "app", "web", "api", "tool", "library"}
        
        return {word for word in words if word not in stopwords and len(word) <= 20}
    
    def _is_valid_term(self, term: str) -> bool:
        """Check if term is valid for domain names"""
        return bool(re.match(r'^[a-z][a-z0-9-]*[a-z0-9]$', term))


class HackerNewsTrendSource(TrendSource):
    """Hacker News trending topics and discussions"""
    
    def __init__(self):
        super().__init__("HackerNews", weight=1.1)
        self.base_url = "https://hn.algolia.com/api/v1"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch signals from Hacker News"""
        signals = []
        
        async with AsyncNetworkClient() as client:
            for term in terms:
                try:
                    # Search for term in recent stories
                    url = f"{self.base_url}/search"
                    params = {
                        "query": term,
                        "tags": "story",
                        "numericFilters": f"created_at_i>{int((datetime.utcnow() - timedelta(days=30)).timestamp())}"
                    }
                    
                    data = await client.get(url, params=params)
                    if not data:
                        continue
                    
                    hits = data.get("hits", [])
                    
                    # Calculate score based on points and comments
                    total_points = sum(hit.get("points", 0) for hit in hits)
                    total_comments = sum(hit.get("num_comments", 0) for hit in hits)
                    
                    raw_score = (len(hits) * 5) + (total_points / 100) + (total_comments / 50)
                    score = self.normalize_score(raw_score, 0, 100)
                    
                    signal = TrendSignal(
                        term=term,
                        score=score,
                        source=self.name,
                        timestamp=datetime.utcnow(),
                        metadata={
                            "story_count": len(hits),
                            "total_points": total_points,
                            "total_comments": total_comments,
                            "top_story": hits[0].get("title") if hits else None
                        }
                    )
                    signals.append(signal)
                    
                except Exception as e:
                    self.log_error(e, f"fetching {term}")
        
        self.log_success(len(signals))
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending topics from HN"""
        discovered = set()
        
        async with AsyncNetworkClient() as client:
            # Get front page stories
            try:
                url = f"{self.base_url}/search"
                params = {
                    "tags": "front_page",
                    "hitsPerPage": 50
                }
                
                data = await client.get(url, params=params)
                if data:
                    for hit in data.get("hits", []):
                        # Extract keywords from titles
                        keywords = self._extract_keywords(hit.get("title", ""))
                        discovered.update(keywords)
            
            except Exception as e:
                self.log_error(e, "discovering front page")
            
            # Search for seed term variations
            for term in seed_terms:
                try:
                    url = f"{self.base_url}/search"
                    params = {
                        "query": term,
                        "tags": "story",
                        "hitsPerPage": 30
                    }
                    
                    data = await client.get(url, params=params)
                    if data:
                        for hit in data.get("hits", []):
                            keywords = self._extract_keywords(hit.get("title", ""))
                            discovered.update(keywords)
                
                except Exception as e:
                    self.log_error(e, f"discovering for {term}")
        
        # Clean and filter
        cleaned = [
            term for term in discovered 
            if len(term) > 2 and self._is_valid_term(term)
        ]
        
        self.log_success(len(cleaned), "discovery")
        return cleaned[:limit]
    
    def _extract_keywords(self, text: str) -> Set[str]:
        """Extract tech-relevant keywords"""
        # Remove common HN patterns
        text = re.sub(r'Show HN:|Ask HN:|Tell HN:', '', text)
        text = re.sub(r'\[.*?\]|\(.*?\)', '', text)  # Remove brackets
        
        words = re.findall(r'\b[a-z][a-z0-9]{2,}\b', text.lower())
        
        # Tech-specific stopwords
        stopwords = {
            "the", "and", "for", "with", "from", "that", "this", "your", 
            "how", "why", "what", "when", "where", "show", "ask", "tell"
        }
        
        return {word for word in words if word not in stopwords and len(word) <= 15}
    
    def _is_valid_term(self, term: str) -> bool:
        """Check if term is valid for domains"""
        return bool(re.match(r'^[a-z][a-z0-9-]*[a-z0-9]$', term))


class GoogleTrendSource(TrendSource):
    """Google Trends data source"""
    
    def __init__(self):
        super().__init__("GoogleTrends", weight=1.3)
        self.pytrends = None
        if HAS_PYTRENDS:
            try:
                self.pytrends = TrendReq(
                    hl='en-US', 
                    tz=360,
                    proxies=settings.proxies
                )
            except Exception as e:
                logger.warning(f"Failed to initialize pytrends: {e}")
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch Google Trends signals"""
        signals = []
        
        if not self.pytrends:
            # Fallback data
            fallback_scores = {
                "ai": 0.9, "artificial intelligence": 0.88, "machine learning": 0.85,
                "quantum": 0.75, "quantum computing": 0.78, "blockchain": 0.65,
                "metaverse": 0.60, "web3": 0.70, "defi": 0.68,
                "sustainability": 0.72, "carbon capture": 0.70, "renewable energy": 0.75
            }
            
            for term in terms:
                score = fallback_scores.get(term.lower(), 0.5)
                signal = TrendSignal(
                    term=term,
                    score=score,
                    source=self.name,
                    timestamp=datetime.utcnow(),
                    metadata={"fallback": True}
                )
                signals.append(signal)
            
            return signals
        
        # Real Google Trends data
        for term in terms:
            try:
                self.pytrends.build_payload([term], timeframe='today 3-m')
                interest_over_time = self.pytrends.interest_over_time()
                
                if not interest_over_time.empty and term in interest_over_time.columns:
                    # Calculate trend momentum
                    values = interest_over_time[term].values
                    recent_avg = values[-7:].mean() if len(values) >= 7 else values.mean()
                    older_avg = values[:-7].mean() if len(values) > 7 else values.mean()
                    
                    # Growth rate
                    growth = (recent_avg - older_avg) / max(older_avg, 1)
                    
                    # Normalize current interest
                    current_interest = recent_avg / 100
                    
                    # Combined score
                    score = (current_interest * 0.6 + min(growth, 1) * 0.4)
                    
                    signal = TrendSignal(
                        term=term,
                        score=score,
                        source=self.name,
                        timestamp=datetime.utcnow(),
                        metadata={
                            "current_interest": float(recent_avg),
                            "growth_rate": float(growth),
                            "peak_interest": float(values.max())
                        }
                    )
                    signals.append(signal)
                    
                # Rate limit
                await asyncio.sleep(0.5)
                
            except Exception as e:
                self.log_error(e, f"fetching {term}")
        
        self.log_success(len(signals))
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover related trending topics"""
        discovered = set()
        
        if not self.pytrends:
            # Fallback suggestions
            suggestions = {
                "ai": ["machine learning", "deep learning", "neural networks", "gpt", "llm"],
                "blockchain": ["defi", "nft", "web3", "crypto", "dao"],
                "quantum": ["quantum computing", "qubits", "quantum ml"],
                "bio": ["synthetic biology", "biotech", "genomics", "crispr"]
            }
            
            for term in seed_terms:
                for key, values in suggestions.items():
                    if key in term.lower():
                        discovered.update(values)
            
            return list(discovered)[:limit]
        
        # Real related queries
        for term in seed_terms:
            try:
                self.pytrends.build_payload([term], timeframe='today 3-m')
                
                # Get related queries
                related = self.pytrends.related_queries()
                if term in related:
                    # Rising queries
                    rising = related[term]['rising']
                    if rising is not None and not rising.empty:
                        queries = rising['query'].tolist()
                        discovered.update([q.lower() for q in queries[:10]])
                    
                    # Top queries
                    top = related[term]['top']
                    if top is not None and not top.empty:
                        queries = top['query'].tolist()
                        discovered.update([q.lower() for q in queries[:5]])
                
                await asyncio.sleep(0.5)
                
            except Exception as e:
                self.log_error(e, f"discovering for {term}")
        
        # Clean and filter
        cleaned = [
            self._clean_query(term) for term in discovered 
            if self._is_valid_term(self._clean_query(term))
        ]
        
        self.log_success(len(cleaned), "discovery")
        return cleaned[:limit]
    
    def _clean_query(self, query: str) -> str:
        """Clean Google query for domain use"""
        # Remove common patterns
        query = re.sub(r'\b(what is|how to|best|top)\b', '', query.lower())
        query = re.sub(r'[^\w\s-]', '', query)
        query = re.sub(r'\s+', '', query)
        return query.strip()
    
    def _is_valid_term(self, term: str) -> bool:
        """Check if term is valid for domains"""
        return bool(term and len(term) > 2 and len(term) <= 20)


class RedditTrendSource(TrendSource):
    """Reddit trending topics and discussions"""
    
    def __init__(self):
        super().__init__("Reddit", weight=1.0)
        self.base_url = "https://www.reddit.com"
        self.headers = {"User-Agent": "DomainRadar/2.0"}
        
        if settings.reddit_client_id and settings.reddit_client_secret:
            # TODO: Implement OAuth for better rate limits
            pass
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch Reddit signals"""
        signals = []
        
        async with AsyncNetworkClient() as client:
            for term in terms:
                try:
                    # Search subreddits and posts
                    url = f"{self.base_url}/search.json"
                    params = {
                        "q": term,
                        "sort": "hot",
                        "limit": 25,
                        "t": "month"
                    }
                    
                    response = await client.get(url, params=params, headers=self.headers)
                    if not response:
                        continue
                    
                    posts = response.get("data", {}).get("children", [])
                    
                    # Calculate engagement
                    total_score = sum(post["data"].get("score", 0) for post in posts)
                    total_comments = sum(post["data"].get("num_comments", 0) for post in posts)
                    
                    raw_score = (len(posts) * 4) + (total_score / 1000) + (total_comments / 100)
                    score = self.normalize_score(raw_score, 0, 100)
                    
                    signal = TrendSignal(
                        term=term,
                        score=score,
                        source=self.name,
                        timestamp=datetime.utcnow(),
                        metadata={
                            "post_count": len(posts),
                            "total_score": total_score,
                            "total_comments": total_comments,
                            "top_subreddit": posts[0]["data"].get("subreddit") if posts else None
                        }
                    )
                    signals.append(signal)
                    
                    # Rate limit
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    self.log_error(e, f"fetching {term}")
        
        self.log_success(len(signals))
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending topics from Reddit"""
        discovered = set()
        
        # Tech and startup related subreddits
        subreddits = [
            "technology", "programming", "startups", "entrepreneur",
            "artificialintelligence", "machinelearning", "cryptocurrency",
            "futurology", "science", "gadgets"
        ]
        
        async with AsyncNetworkClient() as client:
            for subreddit in subreddits:
                try:
                    url = f"{self.base_url}/r/{subreddit}/hot.json"
                    params = {"limit": 25}
                    
                    response = await client.get(url, params=params, headers=self.headers)
                    if response:
                        posts = response.get("data", {}).get("children", [])
                        
                        for post in posts:
                            title = post["data"].get("title", "")
                            keywords = self._extract_keywords(title)
                            discovered.update(keywords)
                    
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    self.log_error(e, f"discovering from r/{subreddit}")
        
        # Clean and filter
        cleaned = [
            term for term in discovered 
            if len(term) > 2 and self._is_valid_term(term)
        ]
        
        self.log_success(len(cleaned), "discovery")
        return cleaned[:limit]
    
    def _extract_keywords(self, text: str) -> Set[str]:
        """Extract keywords from Reddit titles"""
        # Remove common Reddit patterns
        text = re.sub(r'\[.*?\]|\(.*?\)', '', text)
        text = re.sub(r'ELI5:|TIL:|YSK:', '', text)
        
        words = re.findall(r'\b[a-z][a-z0-9]{2,}\b', text.lower())
        
        stopwords = {
            "the", "and", "for", "with", "from", "that", "this", "your",
            "reddit", "anyone", "someone", "people", "just", "like", "about"
        }
        
        return {word for word in words if word not in stopwords and len(word) <= 15}
    
    def _is_valid_term(self, term: str) -> bool:
        """Check if term is valid for domains"""
        return bool(re.match(r'^[a-z][a-z0-9-]*[a-z0-9]$', term))


class ProductHuntTrendSource(TrendSource):
    """Product Hunt trending products and technologies"""
    
    def __init__(self):
        super().__init__("ProductHunt", weight=1.1)
        self.base_url = "https://api.producthunt.com/v2/api/graphql"
        self.headers = {}
        if settings.product_hunt_token:
            self.headers["Authorization"] = f"Bearer {settings.product_hunt_token}"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch Product Hunt signals"""
        if not settings.product_hunt_token:
            return []
        
        signals = []
        
        async with AsyncNetworkClient() as client:
            for term in terms:
                try:
                    # GraphQL query for searching products
                    query = """
                    query searchProducts($query: String!) {
                        posts(first: 20, query: $query, order: VOTES) {
                            edges {
                                node {
                                    name
                                    tagline
                                    votesCount
                                    commentsCount
                                    createdAt
                                }
                            }
                        }
                    }
                    """
                    
                    variables = {"query": term}
                    
                    response = await client.post(
                        self.base_url,
                        json={"query": query, "variables": variables},
                        headers=self.headers
                    )
                    
                    if response:
                        posts = response.get("data", {}).get("posts", {}).get("edges", [])
                        
                        # Calculate momentum
                        total_votes = sum(p["node"].get("votesCount", 0) for p in posts)
                        total_comments = sum(p["node"].get("commentsCount", 0) for p in posts)
                        
                        raw_score = (len(posts) * 5) + (total_votes / 50) + (total_comments / 10)
                        score = self.normalize_score(raw_score, 0, 100)
                        
                        signal = TrendSignal(
                            term=term,
                            score=score,
                            source=self.name,
                            timestamp=datetime.utcnow(),
                            metadata={
                                "product_count": len(posts),
                                "total_votes": total_votes,
                                "total_comments": total_comments
                            }
                        )
                        signals.append(signal)
                    
                except Exception as e:
                    self.log_error(e, f"fetching {term}")
        
        self.log_success(len(signals))
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover trending products and technologies"""
        if not settings.product_hunt_token:
            return []
        
        discovered = set()
        
        # For now, return empty - can be implemented with proper GraphQL queries
        return []


class ArxivTrendSource(TrendSource):
    """ArXiv research paper trends"""
    
    def __init__(self):
        super().__init__("ArXiv", weight=1.2)
        self.base_url = "https://export.arxiv.org/api/query"
    
    async def fetch_signals(self, terms: List[str]) -> List[TrendSignal]:
        """Fetch ArXiv paper signals"""
        signals = []
        
        async with AsyncNetworkClient() as client:
            for term in terms:
                try:
                    params = {
                        "search_query": f"all:{term}",
                        "start": 0,
                        "max_results": 50,
                        "sortBy": "submittedDate",
                        "sortOrder": "descending"
                    }
                    
                    response = await client.get_text(self.base_url, params=params)
                    if not response:
                        continue
                    
                    # Parse feed
                    feed = feedparser.parse(response)
                    entries = feed.entries
                    
                    # Count recent papers (last 30 days)
                    recent_papers = [
                        e for e in entries 
                        if self._is_recent_paper(e.get("published"))
                    ]
                    
                    # Calculate score based on paper volume and recency
                    raw_score = len(recent_papers) * 10 + len(entries) * 2
                    score = self.normalize_score(raw_score, 0, 100)
                    
                    signal = TrendSignal(
                        term=term,
                        score=score,
                        source=self.name,
                        timestamp=datetime.utcnow(),
                        metadata={
                            "total_papers": len(entries),
                            "recent_papers": len(recent_papers),
                            "categories": self._extract_categories(entries)
                        }
                    )
                    signals.append(signal)
                    
                except Exception as e:
                    self.log_error(e, f"fetching {term}")
        
        self.log_success(len(signals))
        return signals
    
    async def discover_trends(self, seed_terms: List[str], limit: int = 50) -> List[str]:
        """Discover research trends"""
        discovered = set()
        
        # Categories relevant to tech/AI
        categories = ["cs.AI", "cs.LG", "cs.CL", "cs.CV", "cs.RO"]
        
        async with AsyncNetworkClient() as client:
            for category in categories:
                try:
                    params = {
                        "search_query": f"cat:{category}",
                        "start": 0,
                        "max_results": 20,
                        "sortBy": "submittedDate",
                        "sortOrder": "descending"
                    }
                    
                    response = await client.get_text(self.base_url, params=params)
                    if response:
                        feed = feedparser.parse(response)
                        
                        for entry in feed.entries:
                            # Extract keywords from titles and abstracts
                            text = f"{entry.get('title', '')} {entry.get('summary', '')}"
                            keywords = self._extract_research_keywords(text)
                            discovered.update(keywords)
                
                except Exception as e:
                    self.log_error(e, f"discovering {category}")
        
        # Clean and filter
        cleaned = [
            term for term in discovered 
            if len(term) > 3 and self._is_valid_term(term)
        ]
        
        self.log_success(len(cleaned), "discovery")
        return cleaned[:limit]
    
    def _is_recent_paper(self, date_str: str, days: int = 30) -> bool:
        """Check if paper is recent"""
        if not date_str:
            return False
        try:
            # Parse ArXiv date format
            date = datetime.strptime(date_str[:10], "%Y-%m-%d")
            return (datetime.utcnow() - date).days <= days
        except:
            return False
    
    def _extract_categories(self, entries: List[Dict]) -> List[str]:
        """Extract unique categories"""
        categories = set()
        for entry in entries[:10]:  # Sample first 10
            for tag in entry.get("tags", []):
                if "term" in tag:
                    categories.add(tag["term"])
        return list(categories)
    
    def _extract_research_keywords(self, text: str) -> Set[str]:
        """Extract research-relevant keywords"""
        # Remove LaTeX and special characters
        text = re.sub(r'\$.*?\$', '', text)
        text = re.sub(r'\\[a-zA-Z]+', '', text)
        
        # Extract compound terms
        compounds = re.findall(r'\b[a-z]+(?:\s+[a-z]+){0,2}\b', text.lower())
        
        keywords = set()
        for compound in compounds:
            # Convert to domain-friendly format
            term = compound.replace(' ', '')
            if 4 <= len(term) <= 15:
                keywords.add(term)
        
        return keywords
    
    def _is_valid_term(self, term: str) -> bool:
        """Check if term is valid for domains"""
        return bool(re.match(r'^[a-z][a-z0-9]*$', term))