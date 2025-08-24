"""Feature extraction for domain scoring"""

import re
import math
from collections import Counter
from typing import Dict, List, Optional, Tuple

import numpy as np
from loguru import logger

from ..utils import get_domain_parts
from .models import DomainFeatures


class FeatureExtractor:
    """Extract features from domain names for ML scoring"""
    
    # Common English words for memorability
    COMMON_WORDS = {
        "get", "go", "my", "the", "best", "top", "pro", "max", "plus",
        "smart", "fast", "easy", "simple", "quick", "new", "next", "now",
        "app", "web", "net", "tech", "digital", "online", "cloud", "data"
    }
    
    # Phonetic patterns
    VOWELS = "aeiou"
    CONSONANTS = "bcdfghjklmnpqrstvwxyz"
    
    # Keyboard layout for typability
    QWERTY_ROWS = [
        "qwertyuiop",
        "asdfghjkl",
        "zxcvbnm"
    ]
    
    # Premium indicators
    PREMIUM_PATTERNS = {
        "short": lambda d: len(d) <= 6,
        "one_word": lambda d: not any(c in d for c in "-_0123456789"),
        "memorable": lambda d: any(word in d for word in ["ai", "io", "go", "my", "get"]),
        "tech": lambda d: any(kw in d for kw in ["tech", "app", "cloud", "data", "ai", "ml"]),
        "action": lambda d: any(kw in d for kw in ["buy", "get", "try", "use", "find", "make"])
    }
    
    def __init__(self):
        self.tld_scores = self._initialize_tld_scores()
    
    def extract(self, domain: str) -> DomainFeatures:
        """Extract all features from a domain name"""
        parts = get_domain_parts(domain)
        name = parts["domain"]
        tld = parts["suffix"]
        
        return DomainFeatures(
            # Basic features
            length=len(name),
            word_count=self._count_words(name),
            has_numbers=any(c.isdigit() for c in name),
            has_hyphens="-" in name,
            
            # Linguistic features
            pronounceability_score=self._calculate_pronounceability(name),
            memorability_score=self._calculate_memorability(name),
            typability_score=self._calculate_typability(name),
            
            # Semantic features
            keyword_relevance=self._calculate_keyword_relevance(name),
            industry_alignment=self._calculate_industry_alignment(name),
            sentiment_score=self._calculate_sentiment(name),
            
            # Market features
            tld_premium_score=self.tld_scores.get(f".{tld}", 0.5),
            similar_sales_avg=self._estimate_similar_sales(name, tld),
            search_volume=self._estimate_search_volume(name),
            
            # Technical features
            seo_friendliness=self._calculate_seo_score(name),
            brandability_index=self._calculate_brandability(name),
            
            # Phonetic features
            syllable_count=self._count_syllables(name),
            phonetic_complexity=self._calculate_phonetic_complexity(name)
        )
    
    def _initialize_tld_scores(self) -> Dict[str, float]:
        """Initialize TLD premium scores"""
        return {
            ".com": 1.0,
            ".net": 0.8,
            ".org": 0.7,
            ".ai": 0.95,
            ".io": 0.9,
            ".app": 0.85,
            ".dev": 0.85,
            ".tech": 0.8,
            ".cloud": 0.8,
            ".co": 0.75,
            ".me": 0.7,
            ".xyz": 0.6,
            ".online": 0.6,
            ".digital": 0.65,
            ".store": 0.6,
            ".shop": 0.6,
            ".site": 0.5,
            ".website": 0.5,
            ".space": 0.5,
            ".info": 0.4,
            ".biz": 0.4,
        }
    
    def _count_words(self, name: str) -> int:
        """Count number of words in domain name"""
        # Split by common separators
        words = re.split(r'[-_\d]+', name)
        # Also try to detect camelCase
        camel_words = re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?=[A-Z][a-z]|\b)', name)
        
        return max(len([w for w in words if w]), len(camel_words))
    
    def _calculate_pronounceability(self, name: str) -> float:
        """Calculate how easy it is to pronounce (0-1)"""
        score = 1.0
        
        # Check vowel-consonant ratio
        vowel_count = sum(1 for c in name.lower() if c in self.VOWELS)
        consonant_count = sum(1 for c in name.lower() if c in self.CONSONANTS)
        
        if vowel_count == 0:
            score *= 0.3
        else:
            ratio = vowel_count / (vowel_count + consonant_count)
            if 0.3 <= ratio <= 0.5:
                score *= 1.0
            elif 0.2 <= ratio < 0.3 or 0.5 < ratio <= 0.6:
                score *= 0.8
            else:
                score *= 0.6
        
        # Check for difficult consonant clusters
        difficult_clusters = ["xz", "qx", "zx", "vx", "jx", "qz", "zq"]
        for cluster in difficult_clusters:
            if cluster in name.lower():
                score *= 0.7
        
        # Check for repeated consonants
        for i in range(len(name) - 2):
            if (name[i].lower() in self.CONSONANTS and 
                name[i+1].lower() in self.CONSONANTS and 
                name[i+2].lower() in self.CONSONANTS):
                score *= 0.8
        
        # Bonus for alternating pattern
        alternations = 0
        for i in range(len(name) - 1):
            if ((name[i].lower() in self.VOWELS) != 
                (name[i+1].lower() in self.VOWELS)):
                alternations += 1
        
        if alternations >= len(name) * 0.6:
            score *= 1.1
        
        return min(1.0, score)
    
    def _calculate_memorability(self, name: str) -> float:
        """Calculate how memorable the name is (0-1)"""
        score = 0.5
        
        # Length factor
        if len(name) <= 6:
            score += 0.2
        elif len(name) <= 8:
            score += 0.1
        elif len(name) > 12:
            score -= 0.1
        
        # Common word bonus
        name_lower = name.lower()
        for word in self.COMMON_WORDS:
            if word in name_lower:
                score += 0.15
                break
        
        # Pattern recognition
        if self._has_repetitive_pattern(name):
            score += 0.1
        
        # Uniqueness penalty for too generic
        if name_lower in ["test", "example", "demo", "temp"]:
            score -= 0.3
        
        # Rhyme or alliteration bonus
        if self._has_rhyme_or_alliteration(name):
            score += 0.1
        
        # Number penalty
        if any(c.isdigit() for c in name):
            score -= 0.1
        
        return max(0.0, min(1.0, score))
    
    def _calculate_typability(self, name: str) -> float:
        """Calculate how easy it is to type (0-1)"""
        score = 1.0
        
        # Length penalty
        if len(name) > 10:
            score *= (10 / len(name))
        
        # Check for alternating hands (good for typing)
        left_hand = "qwertasdfgzxcvb"
        right_hand = "yuiophjklnm"
        
        alternations = 0
        for i in range(len(name) - 1):
            if ((name[i].lower() in left_hand and name[i+1].lower() in right_hand) or
                (name[i].lower() in right_hand and name[i+1].lower() in left_hand)):
                alternations += 1
        
        if alternations >= len(name) * 0.4:
            score *= 1.1
        
        # Repeated characters penalty
        for i in range(len(name) - 1):
            if name[i] == name[i+1]:
                score *= 0.9
        
        # Common typos penalty
        typo_prone = ["io", "oi", "mn", "nm", "vw", "wv"]
        for pattern in typo_prone:
            if pattern in name.lower():
                score *= 0.9
        
        # Number mixing penalty
        if any(c.isdigit() for c in name) and any(c.isalpha() for c in name):
            score *= 0.85
        
        return min(1.0, score)
    
    def _calculate_keyword_relevance(self, name: str) -> float:
        """Calculate keyword relevance for SEO (0-1)"""
        score = 0.5
        
        # Technology keywords
        tech_keywords = {
            "ai", "ml", "tech", "cloud", "data", "cyber", "digital", "smart",
            "app", "web", "software", "system", "platform", "solution", "tool"
        }
        
        # Business keywords
        business_keywords = {
            "pro", "plus", "max", "prime", "elite", "premium", "best", "top",
            "global", "world", "international", "group", "corp", "inc", "llc"
        }
        
        name_lower = name.lower()
        
        # Check for tech relevance
        for keyword in tech_keywords:
            if keyword in name_lower:
                score += 0.1
        
        # Check for business relevance
        for keyword in business_keywords:
            if keyword in name_lower:
                score += 0.05
        
        # Exact match bonus
        if name_lower in tech_keywords or name_lower in business_keywords:
            score += 0.2
        
        return min(1.0, score)
    
    def _calculate_industry_alignment(self, name: str) -> float:
        """Calculate alignment with profitable industries (0-1)"""
        industries = {
            "tech": ["tech", "app", "software", "cloud", "data", "ai", "ml", "digital"],
            "finance": ["pay", "coin", "money", "cash", "fund", "invest", "capital", "trade"],
            "health": ["health", "med", "care", "fit", "life", "bio", "wellness"],
            "ecommerce": ["shop", "buy", "store", "market", "cart", "deal", "sale"],
            "education": ["learn", "edu", "course", "teach", "study", "academy", "school"],
            "gaming": ["game", "play", "quest", "level", "score", "win", "battle"],
            "social": ["chat", "talk", "meet", "connect", "friend", "social", "share"]
        }
        
        name_lower = name.lower()
        max_score = 0.3  # Base score
        
        for industry, keywords in industries.items():
            industry_score = 0
            for keyword in keywords:
                if keyword in name_lower:
                    industry_score = 0.7
                    break
            max_score = max(max_score, industry_score)
        
        return max_score
    
    def _calculate_sentiment(self, name: str) -> float:
        """Calculate positive sentiment score (0-1)"""
        positive_words = {
            "best", "top", "pro", "max", "plus", "super", "ultra", "mega",
            "awesome", "great", "good", "nice", "cool", "epic", "hero",
            "win", "success", "grow", "rise", "boost", "power", "strong"
        }
        
        negative_words = {
            "bad", "fail", "loss", "poor", "weak", "slow", "old", "dead",
            "spam", "fake", "scam", "fraud", "illegal", "banned", "blocked"
        }
        
        name_lower = name.lower()
        score = 0.7  # Neutral baseline
        
        # Check positive
        for word in positive_words:
            if word in name_lower:
                score += 0.1
        
        # Check negative
        for word in negative_words:
            if word in name_lower:
                score -= 0.3
        
        return max(0.0, min(1.0, score))
    
    def _estimate_similar_sales(self, name: str, tld: str) -> float:
        """Estimate average price of similar domain sales"""
        # This would connect to real sales data in production
        # For now, use heuristics
        
        base_price = 500  # Base price in USD
        
        # Length multiplier
        if len(name) <= 4:
            base_price *= 10
        elif len(name) <= 6:
            base_price *= 5
        elif len(name) <= 8:
            base_price *= 2
        elif len(name) > 12:
            base_price *= 0.5
        
        # TLD multiplier
        tld_multipliers = {
            "com": 2.0,
            "ai": 1.8,
            "io": 1.5,
            "net": 1.2,
            "org": 1.0,
            "co": 1.0
        }
        
        base_price *= tld_multipliers.get(tld, 0.8)
        
        # Quality multiplier
        if not any(c.isdigit() for c in name) and "-" not in name:
            base_price *= 1.5
        
        # Industry multiplier
        if any(kw in name.lower() for kw in ["ai", "crypto", "nft", "meta"]):
            base_price *= 2.0
        
        return base_price
    
    def _estimate_search_volume(self, name: str) -> int:
        """Estimate monthly search volume"""
        # This would use real search data in production
        # For now, use heuristics
        
        volume = 100  # Base volume
        
        # Common words get more searches
        common_multiplier = sum(
            10 for word in self.COMMON_WORDS 
            if word in name.lower()
        )
        volume *= max(1, common_multiplier)
        
        # Shorter names get more searches
        if len(name) <= 6:
            volume *= 5
        elif len(name) <= 8:
            volume *= 2
        
        # Tech terms boost
        tech_terms = ["ai", "app", "cloud", "data", "api", "saas"]
        if any(term in name.lower() for term in tech_terms):
            volume *= 3
        
        return min(10000, volume)  # Cap at 10k for realism
    
    def _calculate_seo_score(self, name: str) -> float:
        """Calculate SEO friendliness (0-1)"""
        score = 0.7
        
        # Length factor (optimal 6-10 chars)
        if 6 <= len(name) <= 10:
            score += 0.1
        elif len(name) > 15:
            score -= 0.2
        
        # Hyphen penalty (one hyphen ok, more is bad)
        hyphen_count = name.count("-")
        if hyphen_count == 1:
            score -= 0.05
        elif hyphen_count > 1:
            score -= 0.2
        
        # Keyword presence
        if self._calculate_keyword_relevance(name) > 0.7:
            score += 0.1
        
        # Numbers penalty
        if any(c.isdigit() for c in name):
            score -= 0.1
        
        # Easy to spell bonus
        if self._calculate_pronounceability(name) > 0.8:
            score += 0.1
        
        return max(0.0, min(1.0, score))
    
    def _calculate_brandability(self, name: str) -> float:
        """Calculate brandability index (0-1)"""
        score = 0.5
        
        # Uniqueness (not common word)
        if name.lower() not in self.COMMON_WORDS:
            score += 0.2
        
        # No numbers or hyphens
        if not any(c.isdigit() for c in name) and "-" not in name:
            score += 0.2
        
        # Good length (5-8 chars ideal)
        if 5 <= len(name) <= 8:
            score += 0.1
        
        # Starts with strong consonant
        if name and name[0].lower() in "bcdgkmpqrstvz":
            score += 0.1
        
        # Has nice ending
        nice_endings = ["ly", "io", "fy", "er", "up", "it"]
        if any(name.lower().endswith(end) for end in nice_endings):
            score += 0.1
        
        # Premium pattern match
        premium_count = sum(
            1 for pattern, check in self.PREMIUM_PATTERNS.items()
            if check(name.lower())
        )
        score += premium_count * 0.05
        
        return min(1.0, score)
    
    def _count_syllables(self, name: str) -> int:
        """Count syllables in name"""
        name = name.lower()
        count = 0
        previous_was_vowel = False
        
        for char in name:
            is_vowel = char in self.VOWELS
            if is_vowel and not previous_was_vowel:
                count += 1
            previous_was_vowel = is_vowel
        
        # Adjust for silent e
        if name.endswith('e') and count > 1:
            count -= 1
        
        return max(1, count)
    
    def _calculate_phonetic_complexity(self, name: str) -> float:
        """Calculate phonetic complexity (0-1, lower is better)"""
        complexity = 0.0
        
        # Consonant clusters
        consonant_run = 0
        for char in name.lower():
            if char in self.CONSONANTS:
                consonant_run += 1
                if consonant_run >= 3:
                    complexity += 0.1
            else:
                consonant_run = 0
        
        # Difficult sounds
        difficult_combos = ["th", "gh", "ph", "ght", "tch", "dge"]
        for combo in difficult_combos:
            if combo in name.lower():
                complexity += 0.1
        
        # Foreign letter combinations
        foreign_patterns = ["eux", "aux", "ois", "sch", "tsch", "czk"]
        for pattern in foreign_patterns:
            if pattern in name.lower():
                complexity += 0.15
        
        return min(1.0, complexity)
    
    def _has_repetitive_pattern(self, name: str) -> bool:
        """Check if name has repetitive pattern"""
        # Check for repeated substrings
        for length in range(2, len(name) // 2 + 1):
            for i in range(len(name) - length):
                substring = name[i:i+length]
                if name.count(substring) >= 2:
                    return True
        return False
    
    def _has_rhyme_or_alliteration(self, name: str) -> bool:
        """Check for rhyme or alliteration"""
        # Simple check for now
        words = re.split(r'[-_\d]+', name.lower())
        words = [w for w in words if w]
        
        if len(words) >= 2:
            # Alliteration
            if all(w[0] == words[0][0] for w in words if w):
                return True
            
            # Rhyme (same ending)
            if len(words[0]) >= 3 and len(words[-1]) >= 3:
                if words[0][-2:] == words[-1][-2:]:
                    return True
        
        return False
    
    def extract_batch(self, domains: List[str]) -> List[DomainFeatures]:
        """Extract features for multiple domains"""
        features = []
        for domain in domains:
            try:
                features.append(self.extract(domain))
            except Exception as e:
                logger.error(f"Feature extraction failed for {domain}: {e}")
                # Return default features
                features.append(DomainFeatures(
                    length=len(domain),
                    word_count=1,
                    has_numbers=False,
                    has_hyphens=False,
                    pronounceability_score=0.5,
                    memorability_score=0.5,
                    typability_score=0.5,
                    keyword_relevance=0.5,
                    industry_alignment=0.5,
                    sentiment_score=0.5,
                    tld_premium_score=0.5,
                    similar_sales_avg=500,
                    seo_friendliness=0.5,
                    brandability_index=0.5,
                    syllable_count=2,
                    phonetic_complexity=0.5
                ))
        return features