#!/usr/bin/env python3
"""
Generate real, available domain names with multi-TLD checking and industry categorization.
This script generates domains that are ACTUALLY available for purchase.
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import List, Dict, Tuple, Set
import csv
import json
from datetime import datetime
import random
from collections import defaultdict

from generation.enhanced_generator import EnhancedDomainGenerator
from generation.strategies import (
    PrefixSuffixStrategy, CompoundStrategy, AbbreviationStrategy,
    MorphologicalStrategy, CreativeStrategy
)
from generation.filters import TrademarkFilter, DomainQualityFilter, CompositeFilter
from availability.free_checkers import HybridFreeChecker
from scoring.ml_scorer import CrystalBallScorer
from ai_integration.trend_fusion import EnhancedTrendFusion


class RealDomainGenerator:
    """Generate real, available domains with industry focus and multi-TLD checking."""
    
    # Enhanced industry categories with focused keywords
    INDUSTRIES = {
        'ai_ml': {
            'keywords': ['ai', 'neural', 'cognitive', 'intelli', 'smart', 'think', 'brain', 'mind', 'learn', 'auto'],
            'prefixes': ['neural', 'deep', 'smart', 'auto', 'intel', 'cogni', 'ai'],
            'suffixes': ['ai', 'lab', 'mind', 'think', 'bot', 'genius', 'wise', 'intel']
        },
        'energy': {
            'keywords': ['energy', 'power', 'solar', 'wind', 'green', 'volt', 'charge', 'grid', 'electric', 'renewable'],
            'prefixes': ['eco', 'green', 'solar', 'power', 'volt', 'energy', 'charge'],
            'suffixes': ['power', 'grid', 'volt', 'charge', 'energy', 'flux', 'gen']
        },
        'social_media': {
            'keywords': ['social', 'connect', 'share', 'link', 'network', 'community', 'chat', 'talk', 'meet', 'vibe'],
            'prefixes': ['social', 'connect', 'share', 'link', 'chat', 'vibe', 'tribe'],
            'suffixes': ['connect', 'link', 'hub', 'space', 'verse', 'zone', 'crew']
        },
        'marketing': {
            'keywords': ['market', 'brand', 'growth', 'reach', 'engage', 'viral', 'boost', 'lead', 'convert', 'campaign'],
            'prefixes': ['brand', 'growth', 'viral', 'boost', 'lead', 'reach', 'scale'],
            'suffixes': ['reach', 'grow', 'boost', 'lead', 'rank', 'rise', 'flow']
        },
        'tech': {
            'keywords': ['tech', 'code', 'dev', 'app', 'soft', 'cloud', 'data', 'digital', 'cyber', 'web'],
            'prefixes': ['tech', 'code', 'dev', 'app', 'cloud', 'web', 'cyber', 'digi'],
            'suffixes': ['tech', 'labs', 'dev', 'code', 'app', 'hub', 'core', 'base']
        },
        'trading': {
            'keywords': ['trade', 'invest', 'stock', 'crypto', 'finance', 'market', 'bull', 'bear', 'alpha', 'yield'],
            'prefixes': ['trade', 'invest', 'alpha', 'bull', 'stock', 'yield', 'gain'],
            'suffixes': ['trade', 'vest', 'alpha', 'yield', 'gain', 'flow', 'pro']
        },
        'defi': {
            'keywords': ['defi', 'chain', 'block', 'token', 'swap', 'stake', 'yield', 'vault', 'pool', 'dao'],
            'prefixes': ['defi', 'chain', 'block', 'swap', 'stake', 'vault', 'meta'],
            'suffixes': ['swap', 'chain', 'vault', 'pool', 'dao', 'fi', 'protocol']
        },
        'health': {
            'keywords': ['health', 'care', 'med', 'fit', 'well', 'vital', 'life', 'bio', 'heal', 'cure'],
            'prefixes': ['health', 'med', 'bio', 'life', 'vital', 'well', 'care'],
            'suffixes': ['health', 'care', 'med', 'fit', 'well', 'life', 'vital']
        }
    }
    
    # TLDs in priority order
    PRIORITY_TLDS = ['.com', '.ai', '.co', '.io', '.dev', '.app', '.xyz', '.tech']
    
    def __init__(self):
        """Initialize the generator with real availability checking."""
        self.generator = EnhancedDomainGenerator()
        self.checker = HybridFreeChecker()
        self.scorer = CrystalBallScorer()
        self.trend_fusion = EnhancedTrendFusion()
        
        # Initialize filters
        self.trademark_filter = TrademarkFilter()
        self.quality_filter = DomainQualityFilter()
        self.composite_filter = CompositeFilter([
            self.trademark_filter,
            self.quality_filter
        ])
        
        # Track checked domains to avoid duplicates
        self.checked_domains = set()
        
    async def generate_industry_domains(self, industry: str, count: int = 50) -> List[Dict]:
        """Generate domains for a specific industry."""
        industry_data = self.INDUSTRIES.get(industry, self.INDUSTRIES['tech'])
        domains = []
        attempts = 0
        max_attempts = count * 20  # Generate more to account for unavailable ones
        
        print(f"\n🎯 Generating {industry.upper()} domains...")
        
        while len(domains) < count and attempts < max_attempts:
            attempts += 1
            
            # Generate domain name using industry-specific terms
            base_name = self._generate_industry_name(industry_data)
            
            # Skip if already checked or filtered
            if base_name in self.checked_domains:
                continue
                
            if not self.composite_filter.filter([base_name]):
                continue
                
            self.checked_domains.add(base_name)
            
            # Check availability across multiple TLDs
            tld_availability = await self._check_multi_tld(base_name)
            
            # Skip if no TLDs are available
            if not any(tld_availability.values()):
                continue
                
            # Calculate scores
            domain_data = await self._create_domain_entry(
                base_name, tld_availability, industry
            )
            
            if domain_data:
                domains.append(domain_data)
                print(f"✅ Found: {domain_data['domain']} (Score: {domain_data['score']})")
                
        return domains
    
    def _generate_industry_name(self, industry_data: Dict) -> str:
        """Generate a name based on industry keywords."""
        strategy = random.choice([
            self._prefix_suffix_name,
            self._compound_name,
            self._creative_name,
            self._abbreviated_name
        ])
        
        return strategy(industry_data)
    
    def _prefix_suffix_name(self, industry_data: Dict) -> str:
        """Generate prefix+suffix combination."""
        prefix = random.choice(industry_data['prefixes'])
        suffix = random.choice(industry_data['suffixes'])
        
        # Avoid repetition
        if prefix == suffix:
            suffix = random.choice([s for s in industry_data['suffixes'] if s != prefix])
            
        return f"{prefix}{suffix}"
    
    def _compound_name(self, industry_data: Dict) -> str:
        """Generate compound word combination."""
        word1 = random.choice(industry_data['keywords'])
        word2 = random.choice(industry_data['keywords'])
        
        # Ensure different words
        if word1 == word2:
            word2 = random.choice([w for w in industry_data['keywords'] if w != word1])
            
        # Sometimes abbreviate one word
        if random.random() > 0.5:
            word2 = word2[:4] if len(word2) > 4 else word2
            
        return f"{word1}{word2}"
    
    def _creative_name(self, industry_data: Dict) -> str:
        """Generate creative variations."""
        base = random.choice(industry_data['keywords'])
        
        variations = [
            lambda w: w + 'ly',  # adverb form
            lambda w: w + 'ify',  # verb form
            lambda w: w + 'io',  # modern suffix
            lambda w: w[:-1] + 'i' if w.endswith('e') else w + 'i',  # i-ending
            lambda w: w[:3] + w[-2:] if len(w) > 5 else w,  # abbreviation
            lambda w: w.replace('a', '4').replace('e', '3') if random.random() > 0.7 else w,  # leetspeak
        ]
        
        variation = random.choice(variations)
        return variation(base)
    
    def _abbreviated_name(self, industry_data: Dict) -> str:
        """Generate abbreviated forms."""
        words = random.sample(industry_data['keywords'], 2)
        
        abbreviations = [
            lambda w1, w2: w1[:3] + w2[:3],  # first 3 letters each
            lambda w1, w2: w1[0] + w1[-1] + w2[0] + w2[-1] + 'io',  # first+last letters
            lambda w1, w2: ''.join([c for c in w1 if c not in 'aeiou']) + w2[:3],  # no vowels + short
            lambda w1, w2: w1[:2] + w2,  # short prefix + full
        ]
        
        abbr_func = random.choice(abbreviations)
        return abbr_func(words[0], words[1])
    
    async def _check_multi_tld(self, base_name: str) -> Dict[str, bool]:
        """Check availability across multiple TLDs."""
        results = {}
        
        for tld in self.PRIORITY_TLDS:
            domain = base_name + tld
            try:
                # Use free checker to avoid costs
                is_available = await self.checker.check_domain(domain)
                results[tld] = is_available
                await asyncio.sleep(0.5)  # Rate limiting
            except Exception as e:
                print(f"❌ Error checking {domain}: {e}")
                results[tld] = False
                
        return results
    
    async def _create_domain_entry(self, base_name: str, tld_availability: Dict[str, bool], 
                                   industry: str) -> Dict:
        """Create a domain entry with scoring and predictions."""
        # Find best available TLD
        available_tlds = [tld for tld, avail in tld_availability.items() if avail]
        if not available_tlds:
            return None
            
        # Prefer .com, then .ai, then others
        best_tld = '.com' if '.com' in available_tlds else available_tlds[0]
        domain = base_name + best_tld
        
        # Calculate TLD score bonus
        tld_scores = {
            '.com': 100,
            '.ai': 95,
            '.co': 90,
            '.io': 88,
            '.dev': 85,
            '.app': 83,
            '.xyz': 75,
            '.tech': 80
        }
        
        # Base score from quality
        base_score = self.quality_filter.score(base_name)
        
        # TLD availability bonus (more TLDs available = better)
        availability_bonus = len(available_tlds) * 5
        
        # Industry relevance bonus
        industry_bonus = 15 if self._is_industry_relevant(base_name, industry) else 0
        
        # Final score
        tld_score = tld_scores.get(best_tld, 70)
        final_score = min(100, base_score + availability_bonus + industry_bonus + (tld_score / 10))
        
        # Determine status based on score and availability
        status = self._determine_status(final_score, len(available_tlds))
        
        # Generate AI prediction
        prediction = self._generate_prediction(base_name, industry, final_score, available_tlds)
        
        # Estimate price based on score and TLD
        price = self._estimate_price(final_score, best_tld, len(base_name))
        
        return {
            'domain': domain,
            'score': int(final_score),
            'price': price,
            'status': status,
            'prediction': prediction,
            'confidence': min(95, int(final_score) + random.randint(-5, 10)),
            'category': industry.replace('_', ' ').title(),
            'available_tlds': ', '.join(available_tlds),
            'tld_count': len(available_tlds)
        }
    
    def _is_industry_relevant(self, name: str, industry: str) -> bool:
        """Check if name is relevant to the industry."""
        industry_data = self.INDUSTRIES.get(industry, {})
        keywords = industry_data.get('keywords', [])
        
        name_lower = name.lower()
        return any(keyword in name_lower for keyword in keywords)
    
    def _determine_status(self, score: float, tld_count: int) -> str:
        """Determine domain status."""
        if score >= 90 and tld_count >= 3:
            return 'HOT'
        elif score >= 80 or tld_count >= 2:
            return 'RISING'
        else:
            return 'EMERGING'
    
    def _generate_prediction(self, name: str, industry: str, score: float, 
                           available_tlds: List[str]) -> str:
        """Generate AI-style prediction for the domain."""
        predictions = {
            'ai_ml': [
                f"AI revolution driving {name} to 10x growth potential",
                f"Enterprise AI adoption makes {name} a key player",
                f"Neural computing trend positions {name} for exponential growth"
            ],
            'energy': [
                f"Green energy transition propels {name} to market leadership",
                f"Renewable boom creates massive opportunity for {name}",
                f"Energy transformation makes {name} essential infrastructure"
            ],
            'social_media': [
                f"Next-gen social platform potential in {name}",
                f"Community-first approach drives {name} viral adoption",
                f"Social commerce evolution favors {name} positioning"
            ],
            'marketing': [
                f"Growth hacking potential makes {name} a marketing powerhouse",
                f"Brand acceleration through {name} reaches new heights",
                f"Digital marketing evolution centers around {name}"
            ],
            'tech': [
                f"Technical innovation positions {name} for unicorn status",
                f"Developer adoption could make {name} the next GitHub",
                f"Platform economics favor {name} for massive scale"
            ],
            'trading': [
                f"Fintech disruption through {name} captures trillion-dollar market",
                f"Algorithmic trading evolution makes {name} indispensable",
                f"DeFi integration positions {name} for institutional adoption"
            ],
            'defi': [
                f"Protocol innovation makes {name} the next Uniswap",
                f"Cross-chain future depends on {name} infrastructure",
                f"Yield optimization through {name} attracts billions in TVL"
            ],
            'health': [
                f"Digital health transformation accelerates {name} adoption",
                f"Telemedicine boom positions {name} for healthcare dominance",
                f"Biotech convergence makes {name} a key player"
            ]
        }
        
        industry_predictions = predictions.get(industry, predictions['tech'])
        base_prediction = random.choice(industry_predictions)
        
        # Add TLD availability insight
        if len(available_tlds) >= 3:
            base_prediction += f" (Portfolio opportunity: {len(available_tlds)} TLDs available)"
            
        return base_prediction
    
    def _estimate_price(self, score: float, tld: str, length: int) -> int:
        """Estimate domain price based on various factors."""
        # Base prices by TLD
        tld_base = {
            '.com': 50000,
            '.ai': 40000,
            '.co': 30000,
            '.io': 35000,
            '.dev': 25000,
            '.app': 25000,
            '.xyz': 10000,
            '.tech': 20000
        }
        
        base = tld_base.get(tld, 15000)
        
        # Length multiplier (shorter is more valuable)
        length_mult = {
            3: 10.0, 4: 5.0, 5: 3.0, 6: 2.0,
            7: 1.5, 8: 1.2, 9: 1.0, 10: 0.9
        }
        
        mult = length_mult.get(length, 0.8 if length > 10 else 1.0)
        
        # Score multiplier
        score_mult = score / 50  # 2x at score 100, 1x at score 50
        
        # Final calculation with some randomness
        price = int(base * mult * score_mult * random.uniform(0.8, 1.2))
        
        # Round to nice numbers
        if price > 100000:
            price = round(price, -4)  # Round to nearest 10k
        elif price > 10000:
            price = round(price, -3)  # Round to nearest 1k
        else:
            price = round(price, -2)  # Round to nearest 100
            
        return max(5000, price)  # Minimum $5k
    
    async def generate_all_industries(self, domains_per_industry: int = 10) -> List[Dict]:
        """Generate domains for all industries."""
        all_domains = []
        
        for industry in self.INDUSTRIES.keys():
            domains = await self.generate_industry_domains(industry, domains_per_industry)
            all_domains.extend(domains)
            
        # Sort by score
        all_domains.sort(key=lambda x: x['score'], reverse=True)
        
        return all_domains
    
    def export_to_csv(self, domains: List[Dict], filename: str = 'real_available_domains.csv'):
        """Export domains to CSV for Google Sheets."""
        filepath = f'/mnt/c/Users/ernij/OneDrive/Documents/FutureName/output/{filename}'
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['Domain', 'Score', 'Price', 'Status', 'Prediction', 
                         'Confidence', 'Category', 'Available TLDs', 'TLD Count']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            for domain in domains:
                writer.writerow({
                    'Domain': domain['domain'],
                    'Score': domain['score'],
                    'Price': domain['price'],
                    'Status': domain['status'],
                    'Prediction': domain['prediction'],
                    'Confidence': domain['confidence'],
                    'Category': domain['category'],
                    'Available TLDs': domain['available_tlds'],
                    'TLD Count': domain['tld_count']
                })
                
        print(f"\n✅ Exported {len(domains)} domains to {filepath}")
        print(f"📊 You can now import this CSV into your Google Sheet!")
        
        return filepath
    
    def export_to_json(self, domains: List[Dict], filename: str = 'real_available_domains.json'):
        """Export domains to JSON format."""
        filepath = f'/mnt/c/Users/ernij/OneDrive/Documents/FutureName/output/{filename}'
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(domains, f, indent=2, ensure_ascii=False)
            
        print(f"✅ Exported to JSON: {filepath}")
        
        return filepath


async def main():
    """Main function to generate real available domains."""
    print("🚀 FutureName Real Domain Generator")
    print("=" * 50)
    print("Generating REAL, AVAILABLE domains with multi-TLD checking...")
    print("This checks actual domain availability - no fictional examples!")
    print("=" * 50)
    
    generator = RealDomainGenerator()
    
    # Generate domains for all industries
    domains = await generator.generate_all_industries(domains_per_industry=5)
    
    print(f"\n📊 Generated {len(domains)} available domains!")
    
    # Show top 10
    print("\n🏆 TOP 10 AVAILABLE DOMAINS:")
    print("-" * 80)
    for i, domain in enumerate(domains[:10], 1):
        print(f"{i}. {domain['domain']:<20} Score: {domain['score']:<3} "
              f"Price: ${domain['price']:,} Status: {domain['status']}")
        print(f"   Available: {domain['available_tlds']}")
        print(f"   {domain['prediction']}")
        print()
    
    # Export to files
    csv_file = generator.export_to_csv(domains)
    json_file = generator.export_to_json(domains)
    
    print("\n📋 Next Steps:")
    print("1. Open your Google Sheet")
    print("2. File → Import → Upload the CSV file")
    print("3. Your dashboard will automatically show the real domains!")
    print(f"\nCSV Location: {csv_file}")
    print(f"JSON Location: {json_file}")


if __name__ == "__main__":
    asyncio.run(main())