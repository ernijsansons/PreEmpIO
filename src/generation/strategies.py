"""Name generation strategies for creating brandable domain names"""

import itertools
import random
import re
from abc import ABC, abstractmethod
from typing import List, Set, Dict, Optional

from loguru import logger

from ..utils import sanitize_domain_name


class NameStrategy(ABC):
    """Abstract base class for name generation strategies"""
    
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def generate(self, seed: str, count: int = 100) -> List[str]:
        """Generate names based on the seed term"""
        pass
    
    def clean_names(self, names: List[str]) -> List[str]:
        """Clean and validate generated names"""
        cleaned = []
        seen = set()
        
        for name in names:
            # Sanitize
            clean = sanitize_domain_name(name)
            
            # Validate
            if self.is_valid_name(clean) and clean not in seen:
                cleaned.append(clean)
                seen.add(clean)
        
        return cleaned
    
    def is_valid_name(self, name: str) -> bool:
        """Check if name is valid for domains"""
        if not name or len(name) < 3 or len(name) > 20:
            return False
        
        # Must start with letter
        if not name[0].isalpha():
            return False
        
        # No double hyphens
        if "--" in name:
            return False
        
        # Not all numbers
        if name.replace("-", "").isdigit():
            return False
        
        return True


class PrefixSuffixStrategy(NameStrategy):
    """Generate names using prefixes and suffixes"""
    
    PREFIXES = {
        "tech": ["neo", "meta", "hyper", "ultra", "super", "cyber", "digital", "smart", "intel", "tech"],
        "speed": ["quick", "fast", "rapid", "swift", "turbo", "velocity", "instant", "flash", "bolt", "zoom"],
        "quality": ["prime", "pro", "elite", "premium", "apex", "optimal", "max", "peak", "best", "top"],
        "innovation": ["next", "future", "new", "nova", "fresh", "modern", "advance", "evolve", "innovate", "pioneer"],
        "scale": ["mega", "giga", "macro", "micro", "nano", "global", "universal", "omni", "multi", "poly"],
        "data": ["data", "info", "intel", "insight", "analytics", "metric", "stat", "track", "monitor", "observe"],
        "ai": ["ai", "ml", "neural", "cognitive", "brain", "mind", "think", "learn", "adapt", "smart"],
        "web3": ["chain", "block", "crypto", "defi", "token", "coin", "ledger", "hash", "node", "peer"],
        "bio": ["bio", "life", "gene", "cell", "organ", "health", "vital", "living", "natural", "eco"],
        "energy": ["volt", "watt", "power", "energy", "charge", "electric", "solar", "wind", "thermal", "kinetic"]
    }
    
    SUFFIXES = {
        "platform": ["hub", "base", "platform", "center", "central", "core", "hq", "home", "place", "spot"],
        "service": ["ly", "ify", "io", "it", "up", "on", "go", "now", "app", "api"],
        "business": ["labs", "works", "tech", "soft", "ware", "systems", "solutions", "group", "team", "co"],
        "action": ["sync", "link", "connect", "flow", "stream", "cast", "send", "share", "move", "shift"],
        "data": ["base", "store", "vault", "bank", "pool", "lake", "warehouse", "mart", "cache", "buffer"],
        "creation": ["forge", "factory", "maker", "builder", "creator", "studio", "workshop", "lab", "bench", "craft"],
        "network": ["net", "network", "mesh", "grid", "web", "link", "connect", "bridge", "route", "path"],
        "intelligence": ["iq", "genius", "wise", "smart", "brain", "mind", "think", "logic", "reason", "sense"],
        "growth": ["grow", "scale", "expand", "boost", "rise", "climb", "soar", "leap", "jump", "surge"],
        "future": ["next", "tomorrow", "future", "ahead", "forward", "beyond", "later", "soon", "coming", "new"]
    }
    
    def __init__(self):
        super().__init__("PrefixSuffix")
    
    def generate(self, seed: str, count: int = 100) -> List[str]:
        """Generate names using prefix/suffix combinations"""
        names = set()
        base = sanitize_domain_name(seed)
        
        # Direct prefix + base combinations
        for category, prefixes in self.PREFIXES.items():
            for prefix in prefixes:
                names.add(prefix + base)
                # With hyphen
                if len(prefix) > 2 and len(base) > 2:
                    names.add(f"{prefix}-{base}")
        
        # Direct base + suffix combinations
        for category, suffixes in self.SUFFIXES.items():
            for suffix in suffixes:
                names.add(base + suffix)
                # With hyphen for longer suffixes
                if len(suffix) > 3 and len(base) > 2:
                    names.add(f"{base}-{suffix}")
        
        # Prefix + base + suffix
        for p_cat, prefixes in self.PREFIXES.items():
            for s_cat, suffixes in self.SUFFIXES.items():
                # Only combine related categories
                if self._categories_match(p_cat, s_cat):
                    for prefix in prefixes[:3]:  # Limit combinations
                        for suffix in suffixes[:3]:
                            if len(prefix) + len(base) + len(suffix) <= 15:
                                names.add(prefix + base + suffix)
        
        # Clean and return
        cleaned = self.clean_names(list(names))
        random.shuffle(cleaned)
        return cleaned[:count]
    
    def _categories_match(self, cat1: str, cat2: str) -> bool:
        """Check if categories are compatible"""
        compatible = {
            "tech": ["platform", "service", "network"],
            "ai": ["intelligence", "platform", "service"],
            "data": ["platform", "intelligence", "service"],
            "web3": ["network", "platform", "service"],
            "innovation": ["creation", "future", "growth"]
        }
        
        return cat2 in compatible.get(cat1, [cat2])


class CompoundStrategy(NameStrategy):
    """Generate compound word combinations"""
    
    COMPOUND_WORDS = {
        "tech": ["tech", "code", "app", "web", "net", "digital", "cyber", "data", "cloud", "edge"],
        "action": ["run", "go", "move", "flow", "sync", "link", "connect", "build", "make", "create"],
        "quality": ["smart", "wise", "bright", "clear", "pure", "true", "real", "live", "active", "dynamic"],
        "object": ["box", "hub", "lab", "kit", "tool", "gear", "deck", "stack", "pack", "set"],
        "nature": ["wave", "pulse", "spark", "flash", "storm", "stream", "river", "ocean", "mountain", "sky"],
        "abstract": ["mind", "idea", "dream", "vision", "thought", "logic", "reason", "sense", "feel", "know"]
    }
    
    def __init__(self):
        super().__init__("Compound")
    
    def generate(self, seed: str, count: int = 100) -> List[str]:
        """Generate compound word combinations"""
        names = set()
        base = sanitize_domain_name(seed)
        
        # Extract key parts from seed
        seed_parts = self._extract_parts(seed)
        
        # Combine with compound words
        for category, words in self.COMPOUND_WORDS.items():
            for word in words:
                # base + word
                names.add(base + word)
                names.add(word + base)
                
                # With parts
                for part in seed_parts:
                    if part != base:
                        names.add(part + word)
                        names.add(word + part)
        
        # Double compounds
        all_words = [w for words in self.COMPOUND_WORDS.values() for w in words]
        for word1, word2 in itertools.combinations(all_words, 2):
            if len(word1) + len(word2) <= 12:
                names.add(word1 + word2)
        
        # Add seed-based compounds
        for part in seed_parts:
            for word in all_words[:20]:  # Limit
                if len(part) + len(word) <= 15:
                    names.add(part + word)
                    names.add(word + part)
        
        cleaned = self.clean_names(list(names))
        random.shuffle(cleaned)
        return cleaned[:count]
    
    def _extract_parts(self, seed: str) -> List[str]:
        """Extract meaningful parts from seed"""
        parts = []
        
        # Split on spaces and common separators
        tokens = re.split(r'[\s\-_]+', seed.lower())
        parts.extend(tokens)
        
        # Extract compound parts
        for token in tokens:
            # Look for camelCase
            camel_parts = re.findall(r'[A-Z][a-z]+|[a-z]+', token)
            parts.extend([p.lower() for p in camel_parts])
        
        # Clean and dedupe
        cleaned = []
        seen = set()
        for part in parts:
            clean = sanitize_domain_name(part)
            if len(clean) >= 3 and clean not in seen:
                cleaned.append(clean)
                seen.add(clean)
        
        return cleaned


class AbbreviationStrategy(NameStrategy):
    """Generate names using abbreviations and acronyms"""
    
    def __init__(self):
        super().__init__("Abbreviation")
    
    def generate(self, seed: str, count: int = 100) -> List[str]:
        """Generate abbreviated names"""
        names = set()
        base = sanitize_domain_name(seed)
        
        # Get parts
        parts = self._extract_parts(seed)
        
        # Acronyms
        if len(parts) >= 2:
            # First letters
            acronym = "".join(p[0] for p in parts if p)
            if len(acronym) >= 2:
                names.add(acronym)
                # With common suffixes
                for suffix in ["io", "ai", "ly", "app", "hub", "lab"]:
                    names.add(acronym + suffix)
        
        # Abbreviations
        for part in parts:
            if len(part) >= 4:
                # Vowel removal
                abbrev = self._remove_vowels(part)
                if len(abbrev) >= 3:
                    names.add(abbrev)
                    # With suffixes
                    for suffix in ["r", "er", "ly", "io"]:
                        names.add(abbrev + suffix)
                
                # First + last letters
                if len(part) >= 5:
                    fl = part[0] + part[-1]
                    for middle in ["x", "z", "q"]:
                        names.add(fl[0] + middle + fl[1])
        
        # Phonetic abbreviations
        phonetic = self._phonetic_abbreviate(seed)
        names.update(phonetic)
        
        # Letter + number combinations
        for name in list(names)[:20]:
            for num in ["2", "3", "4", "8", "9"]:
                names.add(name + num)
                names.add(num + name)
        
        cleaned = self.clean_names(list(names))
        random.shuffle(cleaned)
        return cleaned[:count]
    
    def _extract_parts(self, seed: str) -> List[str]:
        """Extract parts from seed"""
        parts = re.split(r'[\s\-_]+', seed.lower())
        return [sanitize_domain_name(p) for p in parts if len(p) >= 2]
    
    def _remove_vowels(self, word: str) -> str:
        """Remove vowels but keep first letter"""
        if not word:
            return word
        
        vowels = "aeiou"
        result = word[0]  # Keep first letter
        
        for i, char in enumerate(word[1:], 1):
            if char not in vowels or (i == len(word) - 1):  # Keep last letter
                result += char
        
        return result
    
    def _phonetic_abbreviate(self, phrase: str) -> Set[str]:
        """Create phonetic abbreviations"""
        names = set()
        
        # Common phonetic replacements
        replacements = {
            "you": "u",
            "are": "r", 
            "see": "c",
            "be": "b",
            "why": "y",
            "for": "4",
            "to": "2",
            "too": "2",
            "two": "2",
            "eight": "8",
            "ate": "8",
            "fore": "4",
            "four": "4"
        }
        
        lower = phrase.lower()
        for word, replacement in replacements.items():
            if word in lower:
                phonetic = lower.replace(word, replacement)
                clean = sanitize_domain_name(phonetic)
                if len(clean) >= 3:
                    names.add(clean)
        
        return names


class MorphologicalStrategy(NameStrategy):
    """Generate names using morphological variations"""
    
    MORPHEMES = {
        "prefix": {
            "size": ["mega", "giga", "nano", "micro", "macro"],
            "time": ["pre", "post", "neo", "retro", "proto"],
            "position": ["sub", "super", "inter", "intra", "trans"],
            "quality": ["ultra", "hyper", "meta", "para", "pseudo"]
        },
        "suffix": {
            "agent": ["er", "or", "ant", "ent", "ist"],
            "action": ["ify", "ize", "ate", "tion", "ment"],
            "quality": ["ous", "ful", "less", "able", "ible"],
            "state": ["ity", "ness", "hood", "ship", "dom"]
        },
        "infix": {
            "connective": ["o", "i", "a"],
            "emphasis": ["x", "z", "q"]
        }
    }
    
    def __init__(self):
        super().__init__("Morphological")
    
    def generate(self, seed: str, count: int = 100) -> List[str]:
        """Generate morphological variations"""
        names = set()
        base = sanitize_domain_name(seed)
        roots = self._extract_roots(seed)
        
        # Apply morphological rules
        for root in roots:
            # Prefixes
            for category, prefixes in self.MORPHEMES["prefix"].items():
                for prefix in prefixes:
                    names.add(prefix + root)
            
            # Suffixes
            for category, suffixes in self.MORPHEMES["suffix"].items():
                for suffix in suffixes:
                    # Check phonological compatibility
                    if self._is_compatible(root, suffix):
                        names.add(root + suffix)
            
            # Infixes (for longer roots)
            if len(root) >= 5:
                for infix in self.MORPHEMES["infix"]["connective"]:
                    mid = len(root) // 2
                    names.add(root[:mid] + infix + root[mid:])
        
        # Blend morphemes
        names.update(self._blend_morphemes(roots))
        
        # Apply phonological rules
        names = {self._apply_phonology(name) for name in names}
        
        cleaned = self.clean_names(list(names))
        random.shuffle(cleaned)
        return cleaned[:count]
    
    def _extract_roots(self, seed: str) -> List[str]:
        """Extract root words from seed"""
        roots = []
        parts = re.split(r'[\s\-_]+', seed.lower())
        
        for part in parts:
            clean = sanitize_domain_name(part)
            if len(clean) >= 3:
                roots.append(clean)
                
                # Try to extract Latin/Greek roots
                if len(clean) >= 5:
                    # Remove common suffixes
                    for suffix in ["ing", "ed", "er", "ly", "tion", "ment"]:
                        if clean.endswith(suffix):
                            root = clean[:-len(suffix)]
                            if len(root) >= 3:
                                roots.append(root)
                                break
        
        return list(set(roots))
    
    def _is_compatible(self, root: str, suffix: str) -> bool:
        """Check if root and suffix are phonologically compatible"""
        if not root or not suffix:
            return False
        
        # Avoid double consonants at boundary
        if root[-1] == suffix[0] and root[-1] not in "aeiou":
            return False
        
        # Avoid awkward vowel combinations
        if root[-1] in "aeiou" and suffix[0] in "aeiou":
            if root[-1] == suffix[0]:
                return False
        
        return True
    
    def _blend_morphemes(self, roots: List[str]) -> Set[str]:
        """Blend multiple roots together"""
        blends = set()
        
        for r1, r2 in itertools.combinations(roots, 2):
            if len(r1) >= 3 and len(r2) >= 3:
                # Portmanteau blending
                # Take first part of r1 and last part of r2
                for i in range(2, min(len(r1), 5)):
                    for j in range(1, min(len(r2) - 1, 4)):
                        blend = r1[:i] + r2[j:]
                        if 4 <= len(blend) <= 12:
                            blends.add(blend)
        
        return blends
    
    def _apply_phonology(self, word: str) -> str:
        """Apply phonological rules to make words more pronounceable"""
        if len(word) < 3:
            return word
        
        # Double consonant reduction
        result = re.sub(r'([bcdfghjklmnpqrstvwxyz])\1+', r'\1', word)
        
        # Insert vowel between difficult consonant clusters
        result = re.sub(r'([bcdfghjklmnpqrstvwxyz]{3,})', 
                       lambda m: m.group(1)[0] + 'o' + m.group(1)[1:], 
                       result)
        
        return result


class CreativeStrategy(NameStrategy):
    """Generate creative and unique names using various techniques"""
    
    CREATIVE_PATTERNS = {
        "doubling": ["double", "twin", "duo", "pair", "dual"],
        "reversal": ["reverse", "flip", "mirror", "reflect", "invert"],
        "alternation": ["alternate", "switch", "toggle", "shift", "change"],
        "transformation": ["morph", "transform", "evolve", "mutate", "adapt"]
    }
    
    def __init__(self):
        super().__init__("Creative")
        self.generated_cache = set()
    
    def generate(self, seed: str, count: int = 100) -> List[str]:
        """Generate creative name variations"""
        names = set()
        base = sanitize_domain_name(seed)
        
        # Letter play
        names.update(self._letter_play(base))
        
        # Sound symbolism
        names.update(self._sound_symbolism(base))
        
        # Reduplications
        names.update(self._reduplication(base))
        
        # Neologisms
        names.update(self._create_neologisms(base))
        
        # Stylistic variations
        names.update(self._stylistic_variations(base))
        
        # Ensure uniqueness
        unique_names = names - self.generated_cache
        self.generated_cache.update(unique_names)
        
        cleaned = self.clean_names(list(unique_names))
        random.shuffle(cleaned)
        return cleaned[:count]
    
    def _letter_play(self, base: str) -> Set[str]:
        """Play with letters to create variations"""
        names = set()
        
        # Letter substitution
        substitutions = {
            'c': ['k', 'q'],
            'k': ['c', 'q'],
            's': ['z', 'c'],
            'z': ['s', 'x'],
            'i': ['y', 'e'],
            'y': ['i', 'e'],
            'ph': ['f'],
            'f': ['ph'],
            'x': ['ks', 'z']
        }
        
        for old, new_list in substitutions.items():
            if old in base:
                for new in new_list:
                    names.add(base.replace(old, new))
        
        # Double letters
        for i, char in enumerate(base):
            if char.isalpha() and (i == 0 or base[i-1] != char):
                new_name = base[:i] + char + base[i:]
                if len(new_name) <= 15:
                    names.add(new_name)
        
        return names
    
    def _sound_symbolism(self, base: str) -> Set[str]:
        """Use sound symbolism to create expressive names"""
        names = set()
        
        # Sound symbolic prefixes
        if base[0] in "aeiou":
            names.add("x" + base)  # Sharp start
            names.add("z" + base)  # Buzzing start
        
        # Onomatopoeia-inspired
        sound_patterns = {
            "speed": ["zip", "zoom", "zap", "zing"],
            "impact": ["bam", "pow", "pop", "bang"],
            "flow": ["flow", "flux", "fluid", "stream"],
            "tech": ["beep", "boop", "ping", "byte"]
        }
        
        for category, sounds in sound_patterns.items():
            for sound in sounds:
                if len(sound) + len(base) <= 15:
                    names.add(sound + base)
                    names.add(base + sound)
        
        return names
    
    def _reduplication(self, base: str) -> Set[str]:
        """Create reduplicated forms"""
        names = set()
        
        # Full reduplication
        if len(base) <= 7:
            names.add(base + base)
        
        # Partial reduplication
        if len(base) >= 4:
            # First syllable
            for i in range(2, min(4, len(base))):
                redup = base[:i] + base
                if len(redup) <= 15:
                    names.add(redup)
            
            # Last syllable
            for i in range(2, min(4, len(base))):
                redup = base + base[-i:]
                if len(redup) <= 15:
                    names.add(redup)
        
        # Rhyming reduplication
        if len(base) >= 3:
            # Change first consonant
            rhymes = ["b", "d", "f", "h", "l", "m", "n", "p", "r", "t", "w"]
            for rhyme in rhymes:
                if base[0] != rhyme:
                    rhyming = rhyme + base[1:]
                    compound = base + rhyming
                    if len(compound) <= 15:
                        names.add(compound)
        
        return names
    
    def _create_neologisms(self, base: str) -> Set[str]:
        """Create new words that sound natural"""
        names = set()
        
        # Common neologism patterns
        patterns = {
            "verb_endings": ["ify", "ize", "ate"],
            "noun_endings": ["ity", "ism", "ist", "ics"],
            "adj_endings": ["ish", "ous", "ive", "al"]
        }
        
        for category, endings in patterns.items():
            for ending in endings:
                # Check if base doesn't already have this ending
                if not base.endswith(ending):
                    neo = base + ending
                    if len(neo) <= 15:
                        names.add(neo)
        
        # Blend with tech terminology
        tech_terms = ["bit", "byte", "pixel", "data", "net", "web", "app", "api", "bot", "ai"]
        for term in tech_terms:
            if term not in base:
                # Blend at natural break points
                if len(base) >= 4:
                    mid = len(base) // 2
                    blend1 = base[:mid] + term
                    blend2 = term + base[mid:]
                    
                    for blend in [blend1, blend2]:
                        if len(blend) <= 15:
                            names.add(blend)
        
        return names
    
    def _stylistic_variations(self, base: str) -> Set[str]:
        """Create stylistic variations"""
        names = set()
        
        # Leetspeak variations (limited for professionalism)
        leet_map = {
            'e': '3',
            'a': '4',
            'i': '1',
            'o': '0',
            's': '5'
        }
        
        # Only apply one substitution
        for old, new in leet_map.items():
            if old in base:
                leet = base.replace(old, new, 1)  # Replace only first occurrence
                names.add(leet)
        
        # Minimalist versions
        if len(base) >= 6:
            # Remove middle vowels
            vowels = "aeiou"
            chars = list(base)
            for i in range(1, len(chars) - 1):
                if chars[i] in vowels:
                    minimal = ''.join(chars[:i] + chars[i+1:])
                    if len(minimal) >= 4:
                        names.add(minimal)
                        break
        
        # Add creative suffixes
        creative_suffixes = ["fy", "ly", "sy", "zy", "ry"]
        for suffix in creative_suffixes:
            names.add(base + suffix)
        
        return names


class AIEnhancedStrategy(NameStrategy):
    """Use AI to generate creative names (when API available)"""
    
    def __init__(self):
        super().__init__("AIEnhanced")
        self.ai_available = False
        
        # Check if AI APIs are available
        from ..config import settings
        if settings.has_ai_apis:
            self.ai_available = True
    
    def generate(self, seed: str, count: int = 100) -> List[str]:
        """Generate AI-enhanced names"""
        names = set()
        base = sanitize_domain_name(seed)
        
        if self.ai_available:
            # Generate with AI
            ai_names = self._generate_with_ai(seed, count * 2)
            names.update(ai_names)
        
        # Always include heuristic generation as fallback
        names.update(self._heuristic_generation(base, count))
        
        cleaned = self.clean_names(list(names))
        random.shuffle(cleaned)
        return cleaned[:count]
    
    def _generate_with_ai(self, seed: str, count: int) -> Set[str]:
        """Generate names using AI (placeholder for actual implementation)"""
        # This would integrate with OpenAI, Anthropic, etc.
        # For now, return empty set
        logger.info(f"AI generation for '{seed}' (not implemented)")
        return set()
    
    def _heuristic_generation(self, base: str, count: int) -> Set[str]:
        """Fallback heuristic generation"""
        names = set()
        
        # Semantic variations
        semantic_variations = {
            "smart": ["intelligent", "clever", "bright", "wise", "genius"],
            "fast": ["quick", "rapid", "swift", "speed", "turbo"],
            "connect": ["link", "join", "bridge", "bond", "unite"],
            "create": ["make", "build", "forge", "craft", "design"],
            "data": ["info", "intel", "insight", "analytics", "metrics"]
        }
        
        # Find semantic matches
        for key, variations in semantic_variations.items():
            if key in base.lower():
                for var in variations:
                    names.add(var + base[len(key):])
                    names.add(base[:base.lower().index(key)] + var)
        
        # Industry-specific generation
        industry_terms = {
            "fintech": ["pay", "coin", "wallet", "ledger", "vault"],
            "healthtech": ["med", "care", "heal", "vital", "wellness"],
            "edtech": ["learn", "edu", "study", "teach", "know"],
            "biotech": ["bio", "gene", "cell", "life", "dna"],
            "cleantech": ["eco", "green", "clean", "pure", "renew"]
        }
        
        for industry, terms in industry_terms.items():
            for term in terms:
                names.add(term + base)
                names.add(base + term)
        
        return names