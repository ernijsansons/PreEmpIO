"""Tests for configuration system"""

import pytest
from pathlib import Path

from src.config import Settings, HOT_TLDS, ALL_HOT_TLDS, TLD_PRICING_TIERS


def test_settings_initialization():
    """Test that settings can be initialized"""
    settings = Settings()
    assert settings is not None
    assert isinstance(settings.project_root, Path)
    assert isinstance(settings.default_tlds, list)
    assert len(settings.default_tlds) > 0


def test_hot_tlds_structure():
    """Test HOT_TLDS structure and content"""
    assert isinstance(HOT_TLDS, dict)
    assert "premium" in HOT_TLDS
    assert "tech" in HOT_TLDS
    assert "business" in HOT_TLDS
    
    # Check some key TLDs are present
    assert ".com" in HOT_TLDS["premium"]
    assert ".ai" in HOT_TLDS["tech"]
    assert ".io" in HOT_TLDS["tech"]
    assert ".dev" in HOT_TLDS["tech"]
    
    # Check all TLDs start with a dot
    for category, tlds in HOT_TLDS.items():
        for tld in tlds:
            assert tld.startswith("."), f"TLD {tld} should start with a dot"


def test_all_hot_tlds():
    """Test ALL_HOT_TLDS is properly flattened"""
    assert isinstance(ALL_HOT_TLDS, list)
    assert len(ALL_HOT_TLDS) > 50  # We should have many TLDs
    assert ".com" in ALL_HOT_TLDS
    assert ".ai" in ALL_HOT_TLDS
    
    # Check no duplicates
    assert len(ALL_HOT_TLDS) == len(set(ALL_HOT_TLDS))


def test_tld_pricing_tiers():
    """Test TLD pricing tier structure"""
    assert isinstance(TLD_PRICING_TIERS, dict)
    assert "premium" in TLD_PRICING_TIERS
    assert "budget" in TLD_PRICING_TIERS
    
    # Premium should include .com and .ai
    assert ".com" in TLD_PRICING_TIERS["premium"]
    assert ".ai" in TLD_PRICING_TIERS["premium"]
    
    # Budget should include .xyz
    assert ".xyz" in TLD_PRICING_TIERS["budget"]


def test_settings_properties():
    """Test settings properties and methods"""
    settings = Settings()
    
    # Test proxies property
    assert settings.proxies is None or isinstance(settings.proxies, dict)
    
    # Test all_tlds property
    all_tlds = settings.all_tlds
    assert isinstance(all_tlds, list)
    assert len(all_tlds) > len(settings.default_tlds)
    
    # Test tld_categories
    categories = settings.tld_categories
    assert categories == HOT_TLDS
    
    # Test API checks
    assert isinstance(settings.has_ai_apis, bool)
    assert isinstance(settings.has_registrar_apis, bool)


def test_get_tlds_by_budget():
    """Test TLD filtering by budget"""
    settings = Settings()
    
    # High budget should return all TLDs
    expensive_tlds = settings.get_tlds_by_budget(100)
    assert len(expensive_tlds) == len(ALL_HOT_TLDS)
    
    # Medium budget
    medium_tlds = settings.get_tlds_by_budget(25)
    assert len(medium_tlds) < len(ALL_HOT_TLDS)
    assert ".com" in medium_tlds
    assert ".ai" in medium_tlds
    
    # Low budget
    cheap_tlds = settings.get_tlds_by_budget(10)
    assert len(cheap_tlds) < len(medium_tlds)
    assert ".xyz" in cheap_tlds


def test_email_parsing():
    """Test email list parsing"""
    # Test with comma-separated string
    settings = Settings(email_to_addresses="test1@example.com, test2@example.com")
    assert settings.email_to_addresses == ["test1@example.com", "test2@example.com"]
    
    # Test with list
    settings = Settings(email_to_addresses=["test@example.com"])
    assert settings.email_to_addresses == ["test@example.com"]


def test_directory_creation(tmp_path, monkeypatch):
    """Test that directories are created properly"""
    # Use temporary directory for testing
    monkeypatch.setattr("src.config.Settings.project_root", tmp_path)
    
    settings = Settings()
    settings.output_dir = tmp_path / "output"
    settings.cache_dir = tmp_path / "cache"
    settings.data_dir = tmp_path / "data"
    settings.logs_dir = tmp_path / "logs"
    
    settings.create_directories()
    
    assert settings.output_dir.exists()
    assert settings.cache_dir.exists()
    assert settings.data_dir.exists()
    assert settings.logs_dir.exists()


def test_scoring_weights():
    """Test that scoring weights are properly set"""
    settings = Settings()
    
    # Check all weights are set
    assert settings.trend_weight > 0
    assert settings.prediction_weight > 0
    assert settings.availability_weight > 0
    assert settings.brandability_weight > 0
    assert settings.pronounceability_weight > 0
    assert settings.length_weight > 0
    
    # Check weights sum to 1.0
    total_weight = (
        settings.trend_weight +
        settings.prediction_weight +
        settings.availability_weight +
        settings.brandability_weight +
        settings.pronounceability_weight +
        settings.length_weight
    )
    assert abs(total_weight - 1.0) < 0.001


def test_feature_flags():
    """Test feature flags default values"""
    settings = Settings()
    
    assert isinstance(settings.enable_auto_purchase, bool)
    assert isinstance(settings.enable_ml_scoring, bool)
    assert isinstance(settings.enable_trademark_check, bool)
    assert isinstance(settings.enable_social_check, bool)
    assert isinstance(settings.enable_company_check, bool)
    
    # Check defaults
    assert settings.enable_auto_purchase is False  # Should be off by default for safety
    assert settings.enable_ml_scoring is True
    assert settings.enable_trademark_check is True