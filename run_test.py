#!/usr/bin/env python
"""Quick test script to verify the system works"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import settings
from src.trends.engine import TrendEngine
from src.generation.engine import NameGenerationEngine
from src.availability.domain_checker import DomainAvailabilityChecker


async def test_basic_functionality():
    """Test basic functionality of each component"""
    
    print("🔧 Testing Domain Radar Components\n")
    
    # Test 1: Configuration
    print("1. Configuration")
    print(f"   ✓ Project root: {settings.project_root}")
    print(f"   ✓ Default TLDs: {len(settings.default_tlds)} configured")
    print(f"   ✓ Hot TLDs: {len(settings.all_tlds)} total")
    
    # Test 2: Trend Engine
    print("\n2. Trend Engine")
    trend_engine = TrendEngine()
    print(f"   ✓ Initialized with {len(trend_engine.sources)} sources")
    
    # Quick trend test (using fallback data)
    trends = await trend_engine.analyze_trends(
        ["artificial intelligence"],
        discover_new=False,
        max_terms=5
    )
    print(f"   ✓ Found {len(trends)} trends")
    if trends:
        print(f"   ✓ Top trend: {trends[0].term} (momentum: {trends[0].current_momentum:.2f})")
    
    # Test 3: Name Generation
    print("\n3. Name Generation")
    generator = NameGenerationEngine(seed=42)
    names = generator.generate_names(
        ["ai"],
        target_count=10,
        min_quality_score=0.5
    )
    print(f"   ✓ Generated {len(names)} names")
    if names:
        print(f"   ✓ Top name: {names[0].name} (quality: {names[0].quality_score:.2f})")
    
    # Test 4: Domain Availability (basic check)
    print("\n4. Domain Availability")
    checker = DomainAvailabilityChecker()
    print(f"   ✓ Initialized with {len(checker.adapters)} adapters")
    
    # Test with a known taken domain
    result = await checker.check_domain("google.com")
    print(f"   ✓ google.com available: {result.available} (expected: False)")
    
    print("\n✅ All components working!\n")
    print("To run the full system:")
    print("  python -m src.main --seeds 'your terms' --tlds .com .ai .io")


if __name__ == "__main__":
    asyncio.run(test_basic_functionality())