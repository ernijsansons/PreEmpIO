"""Tests for name generation system"""

import pytest
from unittest.mock import Mock, patch

from src.generation.engine import NameGenerationEngine, GeneratedName
from src.generation.strategies import (
    PrefixSuffixStrategy,
    CompoundStrategy,
    AbbreviationStrategy,
    MorphologicalStrategy,
    CreativeStrategy
)
from src.generation.filters import (
    ProfanityFilter,
    TrademarkFilter,
    LinguisticFilter,
    CulturalFilter,
    DomainQualityFilter,
    FilterResult
)


class TestGenerationStrategies:
    """Test individual generation strategies"""
    
    def test_prefix_suffix_strategy(self):
        """Test prefix/suffix generation"""
        strategy = PrefixSuffixStrategy()
        names = strategy.generate("ai", count=50)
        
        assert len(names) > 0
        assert all(isinstance(name, str) for name in names)
        assert all(3 <= len(name) <= 20 for name in names)
        
        # Check some expected patterns
        generated_str = ' '.join(names)
        assert any(prefix in generated_str for prefix in ["neo", "hyper", "smart"])
        assert any(suffix in generated_str for suffix in ["hub", "ly", "io"])
    
    def test_compound_strategy(self):
        """Test compound word generation"""
        strategy = CompoundStrategy()
        names = strategy.generate("machine learning", count=30)
        
        assert len(names) > 0
        
        # Should extract parts and combine
        generated_str = ' '.join(names).lower()
        assert "machine" in generated_str or "learn" in generated_str
    
    def test_abbreviation_strategy(self):
        """Test abbreviation generation"""
        strategy = AbbreviationStrategy()
        names = strategy.generate("artificial intelligence", count=20)
        
        assert len(names) > 0
        
        # Should include "ai" as abbreviation
        assert any("ai" in name.lower() for name in names)
    
    def test_morphological_strategy(self):
        """Test morphological variations"""
        strategy = MorphologicalStrategy()
        names = strategy.generate("compute", count=20)
        
        assert len(names) > 0
        
        # Should have morphological variations
        generated_str = ' '.join(names)
        # Check for some morphological patterns
        assert any(name.startswith("mega") or name.startswith("micro") 
                  or name.endswith("er") or name.endswith("ify") 
                  for name in names)
    
    def test_creative_strategy(self):
        """Test creative generation"""
        strategy = CreativeStrategy()
        names = strategy.generate("tech", count=20)
        
        assert len(names) > 0
        assert len(set(names)) == len(names)  # Should be unique
        
        # Check for creative variations
        # Should have some letter substitutions or creative patterns
        assert any(name != "tech" for name in names)
    
    def test_strategy_validation(self):
        """Test name validation in strategies"""
        strategy = PrefixSuffixStrategy()
        
        # Test that invalid names are filtered
        assert strategy.is_valid_name("validname")
        assert strategy.is_valid_name("valid-name")
        assert not strategy.is_valid_name("a")  # Too short
        assert not strategy.is_valid_name("a" * 25)  # Too long
        assert not strategy.is_valid_name("-invalid")  # Starts with hyphen
        assert not strategy.is_valid_name("invalid-")  # Ends with hyphen
        assert not strategy.is_valid_name("in--valid")  # Double hyphen
        assert not strategy.is_valid_name("123")  # All numbers


class TestFilters:
    """Test name quality filters"""
    
    def test_profanity_filter(self):
        """Test profanity filtering"""
        filter = ProfanityFilter()
        
        # Clean name should pass
        result = filter.check("cleantech")
        assert result.passed
        assert result.score == 1.0
        
        # Profane name should fail
        result = filter.check("badwordxxx")
        assert not result.passed
        assert result.score == 0.0
        assert len(result.reasons) > 0
    
    def test_trademark_filter(self):
        """Test trademark filtering"""
        filter = TrademarkFilter()
        
        # Non-trademarked name should pass
        result = filter.check("innovatech")
        assert result.passed
        
        # Known trademark should fail
        result = filter.check("googlesearch")
        assert not result.passed
        assert "trademark" in result.reasons[0].lower()
        
        # Similar to trademark should fail
        result = filter.check("amazone")  # Similar to amazon
        assert not result.passed
    
    def test_linguistic_filter(self):
        """Test linguistic quality filtering"""
        filter = LinguisticFilter()
        
        # Pronounceable name should pass
        result = filter.check("dataflow")
        assert result.passed
        assert result.score > 0.7
        
        # Unpronounceable name should have lower score
        result = filter.check("xzqwrt")
        assert result.score < 0.5
        assert "pronounce" in ' '.join(result.reasons).lower()
        
        # Good balance should score well
        result = filter.check("nexopia")
        assert result.score > 0.8
    
    def test_cultural_filter(self):
        """Test cultural sensitivity filtering"""
        filter = CulturalFilter()
        
        # Neutral name should pass
        result = filter.check("techlab")
        assert result.passed
        
        # Culturally sensitive name should fail or score low
        result = filter.check("godmode")
        assert result.score < 0.7
        assert "cultural" in ' '.join(result.reasons).lower()
    
    def test_domain_quality_filter(self):
        """Test overall domain quality"""
        filter = DomainQualityFilter()
        
        # High quality domain
        result = filter.check("datafy")
        assert result.score > 0.7
        
        # Perfect length (5-8 chars)
        result = filter.check("techub")
        length_reasons = [r for r in result.reasons if "length" in r.lower()]
        assert len(length_reasons) == 0
        
        # Too long
        result = filter.check("verylongdomainname")
        assert result.score < 0.5
        assert any("length" in r.lower() for r in result.reasons)


class TestNameGenerationEngine:
    """Test the main generation engine"""
    
    def test_engine_initialization(self):
        """Test engine initialization"""
        engine = NameGenerationEngine(seed=42)
        
        assert len(engine.strategies) >= 5
        assert engine.filter is not None
        assert len(engine.generated_cache) == 0
    
    def test_basic_generation(self):
        """Test basic name generation"""
        engine = NameGenerationEngine(seed=42)
        
        names = engine.generate_names(
            source_terms=["ai", "data"],
            target_count=10,
            min_quality_score=0.3
        )
        
        assert len(names) <= 10
        assert all(isinstance(n, GeneratedName) for n in names)
        assert all(n.quality_score >= 0.3 for n in names)
        assert all(n.source_term in ["ai", "data"] for n in names)
    
    def test_quality_scoring(self):
        """Test that names are sorted by quality"""
        engine = NameGenerationEngine(seed=42)
        
        names = engine.generate_names(
            source_terms=["tech"],
            target_count=20,
            min_quality_score=0.0
        )
        
        # Check descending quality order
        scores = [n.quality_score for n in names]
        assert scores == sorted(scores, reverse=True)
    
    def test_uniqueness(self):
        """Test unique name generation"""
        engine = NameGenerationEngine(seed=42)
        
        names = engine.generate_names(
            source_terms=["cloud"],
            target_count=50,
            unique_only=True
        )
        
        # All names should be unique
        name_strings = [n.name for n in names]
        assert len(name_strings) == len(set(name_strings))
    
    def test_bulk_generation(self):
        """Test bulk generation with batching"""
        engine = NameGenerationEngine(seed=42)
        
        names = engine.generate_bulk(
            source_terms=["ai", "ml"],
            count=100,
            batch_size=50
        )
        
        assert len(names) <= 100
        assert all(isinstance(n, GeneratedName) for n in names)
    
    def test_premium_generation(self):
        """Test premium name generation"""
        engine = NameGenerationEngine(seed=42)
        
        names = engine.generate_premium(
            source_terms=["tech"],
            count=5
        )
        
        assert len(names) <= 5
        
        # Premium names should have high quality
        assert all(n.quality_score >= 0.7 for n in names)
        
        # Premium names should be short and brandable
        assert all(4 <= len(n.name) <= 8 for n in names)
        assert all("-" not in n.name for n in names)  # No hyphens
        assert all(not any(c.isdigit() for c in n.name) for n in names)  # No numbers
    
    def test_variations(self):
        """Test name variations"""
        engine = NameGenerationEngine(seed=42)
        
        names = engine.generate_names(
            source_terms=["app"],
            target_count=5
        )
        
        # Top names should have variations
        for name in names:
            assert isinstance(name.variations, list)
            # Each variation should be valid
            for var in name.variations:
                assert isinstance(var, str)
                assert 3 <= len(var) <= 20
    
    def test_similar_suggestions(self):
        """Test similar name suggestions"""
        engine = NameGenerationEngine()
        
        suggestions = engine.suggest_similar("dataio", count=5)
        
        assert len(suggestions) <= 5
        assert all(isinstance(s, str) for s in suggestions)
        assert "dataio" not in suggestions  # Should not include original
        
        # Should have some variations
        assert any(s.endswith("io") or s.startswith("data") for s in suggestions)
    
    def test_statistics(self):
        """Test statistics tracking"""
        engine = NameGenerationEngine(seed=42)
        
        # Generate some names
        engine.generate_names(["test"], target_count=10)
        
        stats = engine.get_statistics()
        
        assert "total_generated" in stats
        assert "total_filtered" in stats
        assert "pass_rate" in stats
        assert "strategy_stats" in stats
        
        assert stats["total_generated"] >= 0
        assert stats["total_filtered"] >= 0
        assert 0 <= stats["pass_rate"] <= 100
    
    def test_error_handling(self):
        """Test error handling in generation"""
        engine = NameGenerationEngine()
        
        # Mock a strategy to raise an error
        failing_strategy = Mock()
        failing_strategy.name = "FailingStrategy"
        failing_strategy.generate.side_effect = Exception("Test error")
        
        engine.strategies = [failing_strategy]
        
        # Should handle error gracefully
        names = engine.generate_names(["test"], target_count=10)
        
        # Should return empty or partial results
        assert isinstance(names, list)
        
        # Check error was logged in stats
        stats = engine.get_statistics()
        assert stats["strategy_stats"]["FailingStrategy"]["errors"] > 0
    
    @pytest.mark.parametrize("term,min_expected", [
        ("artificial intelligence", 20),
        ("blockchain", 20),
        ("quantum computing", 20),
        ("sustainable energy", 20),
    ])
    def test_various_domains(self, term, min_expected):
        """Test generation for various domain types"""
        engine = NameGenerationEngine(seed=42)
        
        names = engine.generate_names(
            source_terms=[term],
            target_count=50,
            min_quality_score=0.4
        )
        
        assert len(names) >= min_expected
        assert all(n.source_term == term for n in names)
        assert all(n.quality_score >= 0.4 for n in names)