"""Filters for generated names to ensure quality and safety"""

import re
from typing import List, Set, Dict, Tuple
from dataclasses import dataclass

from loguru import logger


@dataclass
class FilterResult:
    """Result of name filtering"""
    name: str
    passed: bool
    reasons: List[str]
    score: float = 1.0


class NameFilter:
    """Base class for name filters"""
    
    def __init__(self, name: str):
        self.name = name
    
    def filter(self, names: List[str]) -> List[FilterResult]:
        """Filter a list of names"""
        results = []
        for name in names:
            result = self.check(name)
            results.append(result)
        return results
    
    def check(self, name: str) -> FilterResult:
        """Check a single name"""
        raise NotImplementedError


class ProfanityFilter(NameFilter):
    """Filter out profane or inappropriate names"""
    
    # Comprehensive list of inappropriate terms in multiple languages
    PROFANITY_PATTERNS = [
        # English profanity patterns (abbreviated for professional use)
        r'\b(f+u+c+k+|s+h+i+t+|a+s+s+|d+a+m+n+|h+e+l+l+)\b',
        r'\b(p+o+r+n+|s+e+x+|x+x+x+|n+u+d+e+)\b',
        # Add more patterns as needed
    ]
    
    # Problematic substrings that might appear in legitimate names
    SUBSTRING_BLACKLIST = {
        "porn", "xxx", "sex", "nude", "drug", "weed", "cocaine",
        "heroin", "meth", "nazi", "hitler", "hate", "kill", "death"
    }
    
    def __init__(self):
        super().__init__("Profanity")
        self.compiled_patterns = [re.compile(p, re.IGNORECASE) for p in self.PROFANITY_PATTERNS]
    
    def check(self, name: str) -> FilterResult:
        """Check for profanity"""
        reasons = []
        
        # Check patterns
        for pattern in self.compiled_patterns:
            if pattern.search(name):
                reasons.append("Contains inappropriate language")
                break
        
        # Check substrings
        name_lower = name.lower()
        for word in self.SUBSTRING_BLACKLIST:
            if word in name_lower:
                reasons.append(f"Contains problematic term: {word}")
                break
        
        # Check letter substitutions (like f*ck)
        deobfuscated = self._deobfuscate(name)
        if deobfuscated != name:
            for word in self.SUBSTRING_BLACKLIST:
                if word in deobfuscated:
                    reasons.append("Contains obfuscated inappropriate term")
                    break
        
        passed = len(reasons) == 0
        score = 1.0 if passed else 0.0
        
        return FilterResult(name, passed, reasons, score)
    
    def _deobfuscate(self, text: str) -> str:
        """Deobfuscate common letter substitutions"""
        substitutions = {
            '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's',
            '7': 't', '8': 'b', '@': 'a', '!': 'i', '$': 's'
        }
        
        result = text.lower()
        for old, new in substitutions.items():
            result = result.replace(old, new)
        
        return result


class TrademarkFilter(NameFilter):
    """Filter out names that might infringe on known trademarks"""
    
    # Major tech/brand trademarks to avoid
    KNOWN_TRADEMARKS = {
        # Tech companies
        "google", "facebook", "meta", "apple", "microsoft", "amazon",
        "netflix", "twitter", "x", "tesla", "uber", "airbnb", "spotify",
        "paypal", "ebay", "alibaba", "tencent", "baidu", "oracle", "ibm",
        "intel", "nvidia", "amd", "qualcomm", "broadcom", "cisco", "dell",
        "hp", "lenovo", "sony", "samsung", "lg", "huawei", "xiaomi",
        
        # Popular services/products
        "iphone", "android", "windows", "macos", "ios", "chrome", "safari",
        "firefox", "whatsapp", "instagram", "tiktok", "snapchat", "zoom",
        "slack", "discord", "reddit", "github", "gitlab", "docker", "kubernetes",
        
        # Financial
        "visa", "mastercard", "amex", "jpmorgan", "goldmansachs", "stripe",
        "square", "coinbase", "binance", "robinhood", "venmo", "zelle",
        
        # Common misspellings/variations
        "googl", "facebok", "amazone", "mircosoft", "aaple"
    }
    
    # Patterns that suggest trademark infringement
    TRADEMARK_PATTERNS = [
        r'^i[A-Z]\w+',  # iPhone, iPad style
        r'\w+OS$',      # iOS, macOS style
        r'^mc\w+',      # McDonald's style
        r'\w+flix$',    # Netflix style
        r'\w+gram$',    # Instagram style
        r'\w+book$',    # Facebook style
    ]
    
    def __init__(self):
        super().__init__("Trademark")
        self.compiled_patterns = [re.compile(p) for p in self.TRADEMARK_PATTERNS]
    
    def check(self, name: str) -> FilterResult:
        """Check for potential trademark infringement"""
        reasons = []
        name_lower = name.lower()
        
        # Direct trademark check
        for tm in self.KNOWN_TRADEMARKS:
            if tm in name_lower:
                reasons.append(f"Contains known trademark: {tm}")
                break
        
        # Similarity check (edit distance)
        if not reasons:
            for tm in self.KNOWN_TRADEMARKS:
                if self._is_too_similar(name_lower, tm):
                    reasons.append(f"Too similar to trademark: {tm}")
                    break
        
        # Pattern check
        for pattern in self.compiled_patterns:
            if pattern.match(name):
                reasons.append("Matches trademark-style pattern")
                break
        
        passed = len(reasons) == 0
        score = 1.0 if passed else 0.0
        
        return FilterResult(name, passed, reasons, score)
    
    def _is_too_similar(self, name: str, trademark: str) -> bool:
        """Check if name is too similar to trademark using edit distance"""
        # Only check if lengths are similar
        if abs(len(name) - len(trademark)) > 2:
            return False
        
        # Calculate Levenshtein distance
        distance = self._levenshtein_distance(name, trademark)
        
        # Too similar if distance is less than 2 for short names
        # or less than 3 for longer names
        max_distance = 2 if len(trademark) <= 6 else 3
        
        return distance < max_distance
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between two strings"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]


class LinguisticFilter(NameFilter):
    """Filter based on linguistic quality and pronounceability"""
    
    def __init__(self):
        super().__init__("Linguistic")
    
    def check(self, name: str) -> FilterResult:
        """Check linguistic quality"""
        reasons = []
        score = 1.0
        
        # Check pronounceability
        pronounce_score = self._pronounceability_score(name)
        if pronounce_score < 0.3:
            reasons.append("Difficult to pronounce")
            score *= 0.5
        
        # Check for awkward letter combinations
        if self._has_awkward_combinations(name):
            reasons.append("Contains awkward letter combinations")
            score *= 0.7
        
        # Check consonant/vowel balance
        balance_score = self._vowel_consonant_balance(name)
        if balance_score < 0.3:
            reasons.append("Poor vowel-consonant balance")
            score *= 0.6
        
        # Check for repetitive patterns
        if self._has_repetitive_patterns(name):
            reasons.append("Contains repetitive patterns")
            score *= 0.8
        
        passed = len(reasons) == 0
        
        return FilterResult(name, passed, reasons, score)
    
    def _pronounceability_score(self, name: str) -> float:
        """Calculate pronounceability score (0-1)"""
        score = 1.0
        
        # Penalize consecutive consonants
        consonants = "bcdfghjklmnpqrstvwxyz"
        consonant_runs = re.findall(f'[{consonants}]{{3,}}', name.lower())
        score -= len(consonant_runs) * 0.2
        
        # Penalize lack of vowels
        vowels = "aeiou"
        vowel_count = sum(1 for c in name.lower() if c in vowels)
        if vowel_count == 0:
            score -= 0.5
        elif vowel_count / len(name) < 0.2:
            score -= 0.3
        
        # Bonus for alternating consonants and vowels
        alternations = 0
        for i in range(len(name) - 1):
            if (name[i].lower() in vowels) != (name[i + 1].lower() in vowels):
                alternations += 1
        
        if alternations > len(name) / 2:
            score += 0.2
        
        return max(0.0, min(1.0, score))
    
    def _has_awkward_combinations(self, name: str) -> bool:
        """Check for awkward letter combinations"""
        awkward = [
            "xz", "qx", "qz", "vx", "zx", "jx", "jq", "vq", "zq",
            "bx", "cx", "dx", "fx", "gx", "hx", "kx", "lx", "mx",
            "nx", "px", "rx", "sx", "tx", "wx", "xx", "zz", "qq"
        ]
        
        name_lower = name.lower()
        return any(combo in name_lower for combo in awkward)
    
    def _vowel_consonant_balance(self, name: str) -> float:
        """Calculate vowel-consonant balance score"""
        vowels = "aeiouy"  # Include y as semi-vowel
        vowel_count = sum(1 for c in name.lower() if c in vowels)
        consonant_count = len(name) - vowel_count
        
        if consonant_count == 0:
            return 0.5  # All vowels is also not ideal
        
        ratio = vowel_count / consonant_count
        
        # Ideal ratio is around 0.6-0.8 (slightly more consonants)
        if 0.4 <= ratio <= 1.0:
            return 1.0
        elif 0.2 <= ratio < 0.4 or 1.0 < ratio <= 1.5:
            return 0.7
        else:
            return 0.3
    
    def _has_repetitive_patterns(self, name: str) -> bool:
        """Check for repetitive patterns"""
        # Check for repeated substrings
        for length in range(2, len(name) // 2 + 1):
            for i in range(len(name) - length * 2 + 1):
                substring = name[i:i + length]
                if name[i + length:i + length * 2] == substring:
                    return True
        
        # Check for too many repeated characters
        for char in set(name.lower()):
            if name.lower().count(char) > max(3, len(name) // 3):
                return True
        
        return False


class CulturalFilter(NameFilter):
    """Filter for cultural sensitivity and international appropriateness"""
    
    # Potentially offensive terms in various languages
    CULTURAL_BLACKLIST = {
        # Religious terms that might be offensive
        "god", "allah", "jesus", "buddha", "krishna", "prophet",
        
        # Political/sensitive terms
        "nazi", "fascist", "communist", "dictator", "terrorist",
        
        # Cultural slurs (abbreviated list)
        # Would be expanded with comprehensive list in production
    }
    
    # Terms that have different meanings in other languages
    PROBLEMATIC_IN_OTHER_LANGUAGES = {
        "pedo": "Spanish: fart",
        "con": "French: vulgar term",
        "poo": "English: feces",
        "wang": "Chinese: surname, but also slang",
        "dong": "Vietnamese: currency, but also slang",
    }
    
    def __init__(self):
        super().__init__("Cultural")
    
    def check(self, name: str) -> FilterResult:
        """Check cultural appropriateness"""
        reasons = []
        score = 1.0
        name_lower = name.lower()
        
        # Check cultural blacklist
        for term in self.CULTURAL_BLACKLIST:
            if term in name_lower:
                reasons.append(f"Contains culturally sensitive term: {term}")
                score = 0.0
                break
        
        # Check problematic terms
        for term, issue in self.PROBLEMATIC_IN_OTHER_LANGUAGES.items():
            if term in name_lower:
                reasons.append(f"Problematic internationally: {issue}")
                score *= 0.5
        
        # Check for number combinations that might be offensive
        if self._has_offensive_numbers(name):
            reasons.append("Contains potentially offensive number combination")
            score *= 0.3
        
        passed = score > 0.7
        
        return FilterResult(name, passed, reasons, score)
    
    def _has_offensive_numbers(self, name: str) -> bool:
        """Check for offensive number combinations"""
        offensive_numbers = ["666", "1488", "88", "14"]  # Various hate symbols
        
        return any(num in name for num in offensive_numbers)


class DomainQualityFilter(NameFilter):
    """Filter for overall domain quality and marketability"""
    
    def __init__(self):
        super().__init__("DomainQuality")
    
    def check(self, name: str) -> FilterResult:
        """Check overall domain quality"""
        reasons = []
        score = 1.0
        
        # Length check
        length_score = self._length_score(name)
        if length_score < 0.5:
            reasons.append(f"Length not optimal ({len(name)} chars)")
        score *= length_score
        
        # Memorability check
        memory_score = self._memorability_score(name)
        if memory_score < 0.5:
            reasons.append("Low memorability")
        score *= memory_score
        
        # Typability check
        type_score = self._typability_score(name)
        if type_score < 0.5:
            reasons.append("Difficult to type")
        score *= type_score
        
        # Brandability check
        brand_score = self._brandability_score(name)
        if brand_score < 0.5:
            reasons.append("Low brandability")
        score *= brand_score
        
        passed = score > 0.5
        
        return FilterResult(name, passed, reasons, score)
    
    def _length_score(self, name: str) -> float:
        """Score based on length (ideal: 5-8 chars)"""
        length = len(name)
        
        if 5 <= length <= 8:
            return 1.0
        elif 4 <= length <= 10:
            return 0.8
        elif 3 <= length <= 12:
            return 0.6
        elif length <= 15:
            return 0.4
        else:
            return 0.2
    
    def _memorability_score(self, name: str) -> float:
        """Score based on memorability factors"""
        score = 1.0
        
        # Penalize numbers (except at end)
        if any(c.isdigit() for c in name[:-1]):
            score *= 0.7
        
        # Penalize hyphens
        if '-' in name:
            score *= 0.8
        
        # Bonus for pronounceable
        if self._is_pronounceable(name):
            score *= 1.1
        
        # Bonus for rhythm
        if self._has_good_rhythm(name):
            score *= 1.1
        
        return min(1.0, score)
    
    def _typability_score(self, name: str) -> float:
        """Score based on ease of typing"""
        score = 1.0
        
        # Check for alternating hands (QWERTY)
        left_hand = "qwertasdfgzxcvb"
        right_hand = "yuiophjklnm"
        
        alternations = 0
        for i in range(len(name) - 1):
            if ((name[i].lower() in left_hand and name[i + 1].lower() in right_hand) or
                (name[i].lower() in right_hand and name[i + 1].lower() in left_hand)):
                alternations += 1
        
        if alternations > len(name) / 2:
            score *= 1.2
        
        # Penalize repeated characters
        for i in range(len(name) - 1):
            if name[i] == name[i + 1]:
                score *= 0.9
        
        return min(1.0, score)
    
    def _brandability_score(self, name: str) -> float:
        """Score based on brandability factors"""
        score = 0.7  # Base score
        
        # Unique/invented words get bonus
        common_words = {"the", "and", "for", "get", "set", "new", "best", "top"}
        if name.lower() not in common_words:
            score += 0.1
        
        # Ends with brandable suffix
        brandable_suffixes = ["ly", "io", "ify", "er", "it", "up", "on"]
        if any(name.lower().endswith(suffix) for suffix in brandable_suffixes):
            score += 0.1
        
        # Starts with strong consonant
        strong_starts = "bcdgkmpqrstvz"
        if name and name[0].lower() in strong_starts:
            score += 0.1
        
        return min(1.0, score)
    
    def _is_pronounceable(self, name: str) -> bool:
        """Basic pronounceability check"""
        vowels = "aeiouy"
        
        # Must have at least one vowel
        if not any(c in vowels for c in name.lower()):
            return False
        
        # No more than 3 consonants in a row
        consonant_run = 0
        for char in name.lower():
            if char not in vowels:
                consonant_run += 1
                if consonant_run > 3:
                    return False
            else:
                consonant_run = 0
        
        return True
    
    def _has_good_rhythm(self, name: str) -> bool:
        """Check if name has good syllabic rhythm"""
        # Simple heuristic: alternating pattern of consonants and vowels
        vowels = "aeiouy"
        pattern = ''.join('V' if c in vowels else 'C' for c in name.lower())
        
        # Good patterns: CVCV, CVCCV, VCVC, etc.
        good_patterns = ["CVCV", "CVCCV", "VCVC", "CVCVCV", "CVCCVC"]
        
        return any(pattern.startswith(p) for p in good_patterns)


class CompositeFilter(NameFilter):
    """Combines multiple filters"""
    
    def __init__(self, filters: List[NameFilter]):
        super().__init__("Composite")
        self.filters = filters
    
    def check(self, name: str) -> FilterResult:
        """Run all filters and combine results"""
        all_reasons = []
        total_score = 1.0
        passed = True
        
        for filter in self.filters:
            result = filter.check(name)
            
            if not result.passed:
                passed = False
                all_reasons.extend([f"{filter.name}: {r}" for r in result.reasons])
            
            total_score *= result.score
        
        # Average the score
        avg_score = total_score ** (1 / len(self.filters)) if self.filters else 1.0
        
        return FilterResult(name, passed, all_reasons, avg_score)