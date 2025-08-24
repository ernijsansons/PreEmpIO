"""Main name generation engine that orchestrates all strategies"""

import asyncio
import random
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from loguru import logger

from ..config import settings
from ..utils import PerformanceTimer, sanitize_domain_name
from .filters import (
    CompositeFilter,
    CulturalFilter,
    DomainQualityFilter,
    LinguisticFilter,
    ProfanityFilter,
    TrademarkFilter,
)
from .strategies import (
    AbbreviationStrategy,
    AIEnhancedStrategy,
    CompoundStrategy,
    CreativeStrategy,
    MorphologicalStrategy,
    PrefixSuffixStrategy,
)


@dataclass
class GeneratedName:
    """Represents a generated domain name with metadata"""
    name: str
    source_term: str
    strategy: str
    quality_score: float
    filters_passed: bool
    filter_reasons: List[str]
    variations: List[str] = None
    
    def __post_init__(self):
        if self.variations is None:
            self.variations = []


class NameGenerationEngine:
    """Industrial-scale name generation engine"""
    
    def __init__(self, seed: int = None):
        """Initialize the engine with optional random seed"""
        if seed is not None:
            random.seed(seed)
        
        self.strategies = self._initialize_strategies()
        self.filter = self._initialize_filters()
        self.generated_cache = set()
        self.stats = defaultdict(int)
    
    def _initialize_strategies(self) -> List:
        """Initialize all generation strategies"""
        strategies = [
            PrefixSuffixStrategy(),
            CompoundStrategy(),
            AbbreviationStrategy(),
            MorphologicalStrategy(),
            CreativeStrategy(),
            AIEnhancedStrategy(),
        ]
        
        logger.info(f"Initialized {len(strategies)} generation strategies")
        return strategies
    
    def _initialize_filters(self) -> CompositeFilter:
        """Initialize the filter pipeline"""
        filters = [
            ProfanityFilter(),
            TrademarkFilter(),
            LinguisticFilter(),
            CulturalFilter(),
            DomainQualityFilter(),
        ]
        
        logger.info(f"Initialized {len(filters)} quality filters")
        return CompositeFilter(filters)
    
    def generate_names(self,
                      source_terms: List[str],
                      target_count: int = 1000,
                      min_quality_score: float = 0.5,
                      unique_only: bool = True) -> List[GeneratedName]:
        """
        Generate domain names from source terms
        
        Args:
            source_terms: List of seed terms to generate from
            target_count: Target number of names to generate
            min_quality_score: Minimum quality score to include
            unique_only: Only return unique names
        
        Returns:
            List of generated names with metadata
        """
        with PerformanceTimer(f"Generating {target_count} names from {len(source_terms)} terms"):
            all_names = []
            
            # Calculate names per term per strategy
            names_per_combination = max(
                50,  # Minimum per combination
                target_count // (len(source_terms) * len(self.strategies))
            )
            
            # Generate names using all strategies for all terms
            for term in source_terms:
                logger.info(f"Generating names for term: {term}")
                
                for strategy in self.strategies:
                    try:
                        # Generate raw names
                        raw_names = strategy.generate(term, names_per_combination * 2)
                        
                        # Filter and score names
                        for name in raw_names:
                            if unique_only and name in self.generated_cache:
                                continue
                            
                            # Run through filters
                            filter_result = self.filter.check(name)
                            
                            if filter_result.score >= min_quality_score:
                                generated = GeneratedName(
                                    name=name,
                                    source_term=term,
                                    strategy=strategy.name,
                                    quality_score=filter_result.score,
                                    filters_passed=filter_result.passed,
                                    filter_reasons=filter_result.reasons
                                )
                                
                                all_names.append(generated)
                                self.generated_cache.add(name)
                                self.stats[f"{strategy.name}_generated"] += 1
                            else:
                                self.stats[f"{strategy.name}_filtered"] += 1
                    
                    except Exception as e:
                        logger.error(f"Error in {strategy.name} for term '{term}': {e}")
                        self.stats[f"{strategy.name}_errors"] += 1
            
            # Sort by quality score
            all_names.sort(key=lambda x: x.quality_score, reverse=True)
            
            # Add variations for top names
            top_names = all_names[:target_count]
            self._add_variations(top_names)
            
            # Log statistics
            self._log_statistics(len(all_names), len(top_names))
            
            return top_names[:target_count]
    
    def generate_bulk(self,
                     source_terms: List[str],
                     count: int = 10000,
                     batch_size: int = 1000) -> List[GeneratedName]:
        """
        Generate names in bulk with batching for memory efficiency
        
        Args:
            source_terms: List of seed terms
            count: Total number of names to generate
            batch_size: Size of each generation batch
        
        Returns:
            List of all generated names
        """
        logger.info(f"Starting bulk generation of {count} names")
        all_names = []
        
        # Process in batches
        batches = (count + batch_size - 1) // batch_size
        
        for i in range(batches):
            batch_count = min(batch_size, count - len(all_names))
            logger.info(f"Generating batch {i + 1}/{batches} ({batch_count} names)")
            
            # Generate batch
            batch_names = self.generate_names(
                source_terms,
                target_count=batch_count,
                min_quality_score=0.4  # Lower threshold for bulk
            )
            
            all_names.extend(batch_names)
            
            # Clear cache periodically to save memory
            if i % 5 == 0 and i > 0:
                self._cleanup_cache()
        
        logger.info(f"Bulk generation complete: {len(all_names)} names generated")
        return all_names
    
    def generate_premium(self,
                        source_terms: List[str],
                        count: int = 100) -> List[GeneratedName]:
        """
        Generate premium quality names with stricter criteria
        
        Args:
            source_terms: List of seed terms
            count: Number of premium names to generate
        
        Returns:
            List of premium quality names
        """
        logger.info(f"Generating {count} premium names")
        
        # Generate more candidates to ensure quality
        candidates = self.generate_names(
            source_terms,
            target_count=count * 10,
            min_quality_score=0.7
        )
        
        # Apply additional premium criteria
        premium_names = []
        
        for name in candidates:
            if self._is_premium(name):
                premium_names.append(name)
                if len(premium_names) >= count:
                    break
        
        logger.info(f"Generated {len(premium_names)} premium names")
        return premium_names
    
    def _add_variations(self, names: List[GeneratedName]):
        """Add TLD and number variations for names"""
        for name in names:
            variations = []
            
            # Number variations
            for num in ["2", "3", "4", "24", "365", "360", "101"]:
                variations.append(f"{name.name}{num}")
                if len(name.name) <= 10:
                    variations.append(f"{num}{name.name}")
            
            # Common modifications
            if not name.name.endswith("s"):
                variations.append(f"{name.name}s")  # Plural
            
            if len(name.name) <= 12:
                variations.append(f"my{name.name}")  # Personalization
                variations.append(f"{name.name}hq")  # Headquarters
                variations.append(f"{name.name}pro")  # Professional
            
            # Validate variations
            valid_variations = []
            for var in variations:
                clean = sanitize_domain_name(var)
                if len(clean) >= 3 and len(clean) <= 20 and clean not in self.generated_cache:
                    valid_variations.append(clean)
            
            name.variations = valid_variations[:5]  # Limit variations
    
    def _is_premium(self, name: GeneratedName) -> bool:
        """Check if name meets premium criteria"""
        # Length criteria
        if not (4 <= len(name.name) <= 8):
            return False
        
        # Quality score criteria
        if name.quality_score < 0.8:
            return False
        
        # No hyphens or numbers
        if "-" in name.name or any(c.isdigit() for c in name.name):
            return False
        
        # Must be pronounceable
        vowels = "aeiou"
        if not any(c in vowels for c in name.name.lower()):
            return False
        
        # Brandable endings
        premium_endings = ["ly", "io", "ify", "app", "lab", "hub"]
        has_premium_ending = any(name.name.endswith(ending) for ending in premium_endings)
        
        # Strong start
        strong_starts = "abcdefghklmnprstvw"
        has_strong_start = name.name and name.name[0].lower() in strong_starts
        
        return has_premium_ending or has_strong_start
    
    def _cleanup_cache(self):
        """Clean up cache to free memory"""
        # Keep only recent entries
        if len(self.generated_cache) > 50000:
            # Convert to list, shuffle, and keep subset
            cache_list = list(self.generated_cache)
            random.shuffle(cache_list)
            self.generated_cache = set(cache_list[:25000])
            logger.info(f"Cleaned cache, kept {len(self.generated_cache)} entries")
    
    def _log_statistics(self, total_generated: int, total_selected: int):
        """Log generation statistics"""
        logger.info(f"Generation complete: {total_selected}/{total_generated} names selected")
        
        # Log strategy performance
        for strategy in self.strategies:
            generated = self.stats.get(f"{strategy.name}_generated", 0)
            filtered = self.stats.get(f"{strategy.name}_filtered", 0)
            errors = self.stats.get(f"{strategy.name}_errors", 0)
            
            if generated + filtered > 0:
                pass_rate = generated / (generated + filtered) * 100
                logger.info(
                    f"{strategy.name}: {generated} passed, {filtered} filtered "
                    f"({pass_rate:.1f}% pass rate), {errors} errors"
                )
    
    def get_statistics(self) -> Dict[str, any]:
        """Get detailed generation statistics"""
        total_generated = sum(v for k, v in self.stats.items() if k.endswith("_generated"))
        total_filtered = sum(v for k, v in self.stats.items() if k.endswith("_filtered"))
        total_errors = sum(v for k, v in self.stats.items() if k.endswith("_errors"))
        
        strategy_stats = {}
        for strategy in self.strategies:
            strategy_stats[strategy.name] = {
                "generated": self.stats.get(f"{strategy.name}_generated", 0),
                "filtered": self.stats.get(f"{strategy.name}_filtered", 0),
                "errors": self.stats.get(f"{strategy.name}_errors", 0),
            }
        
        return {
            "total_generated": total_generated,
            "total_filtered": total_filtered,
            "total_errors": total_errors,
            "pass_rate": total_generated / (total_generated + total_filtered) * 100 if total_generated + total_filtered > 0 else 0,
            "cache_size": len(self.generated_cache),
            "strategy_stats": strategy_stats
        }
    
    def suggest_similar(self, name: str, count: int = 10) -> List[str]:
        """Suggest similar names to a given name"""
        suggestions = set()
        
        # Try different modifications
        # 1. Change suffix
        base = name.rstrip("lyioifyerapp")
        if base != name and len(base) >= 3:
            for suffix in ["ly", "io", "ify", "er", "app", "hub", "lab"]:
                suggestions.add(base + suffix)
        
        # 2. Change prefix
        for prefix in ["my", "get", "the", "go", "be"]:
            if name.startswith(prefix):
                unprefixed = name[len(prefix):]
                if len(unprefixed) >= 3:
                    suggestions.add(unprefixed)
                    for new_prefix in ["my", "get", "try", "use"]:
                        if new_prefix != prefix:
                            suggestions.add(new_prefix + unprefixed)
        
        # 3. Letter substitutions
        substitutions = {
            'c': 'k', 'k': 'c', 'z': 's', 's': 'z',
            'i': 'y', 'y': 'i', 'ph': 'f', 'f': 'ph'
        }
        
        for old, new in substitutions.items():
            if old in name:
                suggestions.add(name.replace(old, new, 1))
        
        # 4. Add/remove common endings
        if name.endswith("s") and len(name) > 4:
            suggestions.add(name[:-1])
        elif not name.endswith("s"):
            suggestions.add(name + "s")
        
        # Filter and validate
        valid_suggestions = []
        for suggestion in suggestions:
            clean = sanitize_domain_name(suggestion)
            if clean != name and len(clean) >= 3 and len(clean) <= 20:
                filter_result = self.filter.check(clean)
                if filter_result.score >= 0.5:
                    valid_suggestions.append(clean)
        
        # Sort by quality
        valid_suggestions.sort(key=lambda x: self.filter.check(x).score, reverse=True)
        
        return valid_suggestions[:count]