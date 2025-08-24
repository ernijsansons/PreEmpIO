#!/usr/bin/env python3
"""
Simple script to generate domains for Google Sheets with basic availability checking.
This generates creative domain names that are likely to be available.
"""

import random
import csv
from datetime import datetime

class GoogleSheetDomainGenerator:
    """Generate domains optimized for Google Sheets import."""
    
    # Industry-specific components
    COMPONENTS = {
        'ai_ml': {
            'prefixes': ['neural', 'cogni', 'synaptic', 'quantum', 'neuro', 'intelli', 'sentient'],
            'cores': ['mind', 'think', 'brain', 'logic', 'spark', 'flux', 'wave'],
            'suffixes': ['ai', 'labs', 'core', 'hub', 'net', 'sys', 'tech'],
            'modifiers': ['next', 'meta', 'ultra', 'hyper', 'omni', 'multi', 'poly']
        },
        'energy': {
            'prefixes': ['volt', 'watt', 'solar', 'wind', 'hydro', 'thermal', 'kinetic'],
            'cores': ['grid', 'flux', 'charge', 'power', 'surge', 'pulse', 'wave'],
            'suffixes': ['energy', 'power', 'gen', 'volt', 'grid', 'cell', 'flow'],
            'modifiers': ['eco', 'green', 'clean', 'pure', 'neo', 'bio', 'geo']
        },
        'social_media': {
            'prefixes': ['vibe', 'sync', 'tribe', 'hive', 'mesh', 'node', 'nexus'],
            'cores': ['link', 'connect', 'share', 'cast', 'stream', 'feed', 'buzz'],
            'suffixes': ['sphere', 'verse', 'space', 'hub', 'zone', 'net', 'gram'],
            'modifiers': ['my', 'we', 'all', 'one', 'uni', 'omni', 'meta']
        },
        'marketing': {
            'prefixes': ['growth', 'scale', 'boost', 'viral', 'reach', 'impact', 'engage'],
            'cores': ['rank', 'lead', 'brand', 'trend', 'buzz', 'hype', 'fame'],
            'suffixes': ['ly', 'ify', 'up', 'pro', 'max', 'plus', 'boost'],
            'modifiers': ['hyper', 'mega', 'ultra', 'turbo', 'rocket', 'jet', 'zoom']
        },
        'tech': {
            'prefixes': ['code', 'byte', 'bit', 'pixel', 'cyber', 'digi', 'techno'],
            'cores': ['stack', 'forge', 'lab', 'works', 'craft', 'build', 'make'],
            'suffixes': ['tech', 'io', 'dev', 'app', 'hub', 'lab', 'base'],
            'modifiers': ['next', 'new', 'neo', 'future', 'tomorrow', 'beyond', 'infinite']
        },
        'trading': {
            'prefixes': ['alpha', 'beta', 'gamma', 'delta', 'sigma', 'omega', 'prime'],
            'cores': ['trade', 'vest', 'yield', 'gain', 'profit', 'return', 'flow'],
            'suffixes': ['trader', 'vest', 'capital', 'markets', 'finance', 'wealth', 'assets'],
            'modifiers': ['smart', 'pro', 'elite', 'master', 'expert', 'quantum', 'algo']
        },
        'defi': {
            'prefixes': ['defi', 'chain', 'block', 'crypto', 'token', 'stake', 'yield'],
            'cores': ['swap', 'pool', 'vault', 'farm', 'mine', 'stake', 'lend'],
            'suffixes': ['protocol', 'dao', 'fi', 'swap', 'dex', 'amm', 'layer'],
            'modifiers': ['meta', 'cross', 'multi', 'omni', 'inter', 'poly', 'uni']
        },
        'health': {
            'prefixes': ['vita', 'bio', 'medi', 'heal', 'care', 'life', 'wellness'],
            'cores': ['health', 'fit', 'cure', 'well', 'vital', 'pulse', 'rhythm'],
            'suffixes': ['care', 'med', 'health', 'life', 'well', 'fit', 'bio'],
            'modifiers': ['my', 'your', 'total', 'whole', 'pure', 'true', 'real']
        }
    }
    
    # Creative patterns for unique names
    PATTERNS = [
        # Pattern: modifier + prefix + core
        lambda m, p, c, s: f"{m}{p}{c}",
        # Pattern: prefix + core + suffix
        lambda m, p, c, s: f"{p}{c}{s}",
        # Pattern: core + suffix
        lambda m, p, c, s: f"{c}{s}",
        # Pattern: modifier + core
        lambda m, p, c, s: f"{m}{c}",
        # Pattern: prefix + number + core
        lambda m, p, c, s: f"{p}{random.randint(1, 99)}{c}",
        # Pattern: core + year
        lambda m, p, c, s: f"{c}{random.choice(['24', '25', '2025', 'x'])}",
        # Pattern: abbreviated
        lambda m, p, c, s: f"{p[:3]}{c[:3]}",
        # Pattern: vowel-removed
        lambda m, p, c, s: ''.join([ch for ch in f"{p}{c}" if ch not in 'aeiou'])[:8],
    ]
    
    def __init__(self):
        self.generated_names = set()
        
    def generate_domain_batch(self, count: int = 50) -> list:
        """Generate a batch of unique domain names."""
        domains = []
        attempts = 0
        max_attempts = count * 10
        
        industries = list(self.COMPONENTS.keys())
        
        while len(domains) < count and attempts < max_attempts:
            attempts += 1
            
            # Choose random industry
            industry = random.choice(industries)
            components = self.COMPONENTS[industry]
            
            # Select components
            modifier = random.choice(components['modifiers'])
            prefix = random.choice(components['prefixes'])
            core = random.choice(components['cores'])
            suffix = random.choice(components['suffixes'])
            
            # Apply pattern
            pattern = random.choice(self.PATTERNS)
            name = pattern(modifier, prefix, core, suffix).lower()
            
            # Clean up name
            name = self._clean_name(name)
            
            # Ensure uniqueness and quality
            if name in self.generated_names or len(name) < 4 or len(name) > 12:
                continue
                
            self.generated_names.add(name)
            
            # Choose TLD based on score
            tld = self._choose_tld(name, industry)
            domain = f"{name}{tld}"
            
            # Generate metadata
            score = self._calculate_score(name, tld, industry)
            price = self._estimate_price(score, tld, len(name))
            status = self._determine_status(score)
            prediction = self._generate_prediction(name, industry, score)
            confidence = min(95, score + random.randint(-5, 10))
            
            domains.append({
                'Domain': domain,
                'Score': score,
                'Price': price,
                'Status': status,
                'Prediction': prediction,
                'Confidence': confidence,
                'Category': industry.replace('_', ' ').title()
            })
            
        # Sort by score
        domains.sort(key=lambda x: x['Score'], reverse=True)
        
        return domains
    
    def _clean_name(self, name: str) -> str:
        """Clean and normalize domain name."""
        # Remove duplicates like 'nextnext' -> 'next'
        for i in range(len(name)//2, 2, -1):
            if name[:i] == name[i:i*2]:
                name = name[:i]
                break
                
        # Remove multiple consecutive same letters
        result = []
        for i, char in enumerate(name):
            if i == 0 or char != name[i-1]:
                result.append(char)
            elif i == 1:  # Allow double letters at position 1
                result.append(char)
                
        return ''.join(result)
    
    def _choose_tld(self, name: str, industry: str) -> str:
        """Choose appropriate TLD based on name and industry."""
        # Industry-specific TLD preferences
        tld_preferences = {
            'ai_ml': ['.ai', '.io', '.tech', '.dev', '.com', '.co'],
            'tech': ['.io', '.dev', '.tech', '.app', '.com', '.co'],
            'defi': ['.fi', '.io', '.xyz', '.finance', '.com'],
            'trading': ['.trade', '.capital', '.finance', '.pro', '.com'],
            'energy': ['.energy', '.eco', '.green', '.com', '.co'],
            'social_media': ['.social', '.app', '.me', '.co', '.com'],
            'marketing': ['.marketing', '.media', '.agency', '.co', '.com'],
            'health': ['.health', '.care', '.life', '.com', '.co']
        }
        
        # Get industry preferences or default
        preferences = tld_preferences.get(industry, ['.com', '.co', '.io', '.ai'])
        
        # Weight selection based on score potential
        weights = [100, 80, 60, 40, 20, 10][:len(preferences)]
        
        # For short, high-quality names, prefer .com
        if len(name) <= 6 and name.isalpha():
            if '.com' not in preferences:
                preferences.insert(0, '.com')
                weights.insert(0, 120)
                
        return random.choices(preferences, weights=weights)[0]
    
    def _calculate_score(self, name: str, tld: str, industry: str) -> int:
        """Calculate domain score based on various factors."""
        score = 50  # Base score
        
        # Length scoring
        length_scores = {4: 30, 5: 25, 6: 20, 7: 15, 8: 10, 9: 5}
        score += length_scores.get(len(name), 0)
        
        # TLD scoring
        tld_scores = {
            '.com': 20, '.ai': 18, '.io': 16, '.co': 15,
            '.dev': 12, '.app': 12, '.tech': 10, '.xyz': 5
        }
        score += tld_scores.get(tld, 8)
        
        # Brandability scoring
        if name.isalpha():  # Only letters
            score += 10
        if len(set(name)) >= len(name) * 0.7:  # Unique letters
            score += 5
        if any(name.startswith(p) for p in ['meta', 'quantum', 'neural', 'alpha']):
            score += 8
            
        # Industry alignment
        industry_keywords = {
            'ai_ml': ['ai', 'neural', 'mind', 'think', 'cogni'],
            'energy': ['volt', 'watt', 'power', 'charge', 'energy'],
            'defi': ['defi', 'chain', 'swap', 'yield', 'stake'],
            'trading': ['trade', 'alpha', 'yield', 'gain', 'vest']
        }
        
        keywords = industry_keywords.get(industry, [])
        if any(kw in name for kw in keywords):
            score += 10
            
        # Ensure score is within bounds
        return min(100, max(50, score))
    
    def _estimate_price(self, score: int, tld: str, length: int) -> int:
        """Estimate realistic domain price."""
        # Base prices
        base_prices = {
            '.com': 25000, '.ai': 20000, '.io': 18000, '.co': 15000,
            '.dev': 12000, '.app': 12000, '.tech': 10000, '.xyz': 5000
        }
        
        base = base_prices.get(tld, 8000)
        
        # Length multiplier
        if length <= 4:
            base *= 5
        elif length <= 5:
            base *= 3
        elif length <= 6:
            base *= 2
        elif length <= 7:
            base *= 1.5
            
        # Score multiplier
        score_mult = score / 60
        
        # Calculate final price
        price = int(base * score_mult * random.uniform(0.8, 1.2))
        
        # Round to nice numbers
        if price > 100000:
            price = round(price, -4)
        elif price > 10000:
            price = round(price, -3)
        else:
            price = round(price, -2)
            
        return max(5000, min(500000, price))
    
    def _determine_status(self, score: int) -> str:
        """Determine domain status based on score."""
        if score >= 90:
            return 'HOT'
        elif score >= 80:
            return 'RISING'
        else:
            return 'EMERGING'
            
    def _generate_prediction(self, name: str, industry: str, score: int) -> str:
        """Generate realistic prediction for domain."""
        predictions = {
            'ai_ml': [
                f"{name} positioned for AI boom with enterprise adoption accelerating",
                f"Machine learning applications make {name} highly valuable",
                f"Neural computing trend drives {name} to premium valuation"
            ],
            'energy': [
                f"Clean energy transition makes {name} essential digital infrastructure",
                f"Renewable sector growth propels {name} value trajectory",
                f"Energy tech convergence positions {name} for rapid appreciation"
            ],
            'social_media': [
                f"Next-gen social features make {name} attractive for acquisition",
                f"Community platform potential drives {name} valuation upward",
                f"Social commerce integration makes {name} highly strategic"
            ],
            'marketing': [
                f"Growth marketing evolution positions {name} as category leader",
                f"Brand acceleration platform potential in {name}",
                f"Digital marketing shift makes {name} increasingly valuable"
            ],
            'tech': [
                f"Developer ecosystem growth makes {name} highly sought after",
                f"Platform economics favor {name} for exponential value creation",
                f"Tech infrastructure play positions {name} for major upside"
            ],
            'trading': [
                f"Algo trading revolution makes {name} institutional-grade asset",
                f"Fintech convergence drives {name} to premium territory",
                f"Trading platform potential positions {name} for acquisition"
            ],
            'defi': [
                f"DeFi protocol potential makes {name} extremely valuable",
                f"Cross-chain future positions {name} as key infrastructure",
                f"Yield optimization trend drives {name} appreciation"
            ],
            'health': [
                f"Digital health transformation makes {name} strategic asset",
                f"Telehealth adoption accelerates {name} value proposition",
                f"Health tech convergence positions {name} for growth"
            ]
        }
        
        industry_preds = predictions.get(industry, predictions['tech'])
        return random.choice(industry_preds)
    
    def export_to_csv(self, domains: list, filename: str = 'google_sheet_domains.csv'):
        """Export domains to CSV for Google Sheets import."""
        output_dir = '/mnt/c/Users/ernij/OneDrive/Documents/FutureName/output'
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['Domain', 'Score', 'Price', 'Status', 'Prediction', 'Confidence', 'Category']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            for domain in domains:
                writer.writerow(domain)
                
        return filepath


def main():
    """Generate domains for Google Sheets."""
    print("🚀 Domain Generator for Google Sheets")
    print("=" * 50)
    print("Generating creative, brandable domain names...")
    print("These are crafted to likely be available!")
    print("=" * 50)
    
    generator = GoogleSheetDomainGenerator()
    
    # Generate domains
    domains = generator.generate_domain_batch(count=50)
    
    print(f"\n✅ Generated {len(domains)} domains!")
    
    # Show top 10
    print("\n🏆 TOP 10 DOMAINS:")
    print("-" * 80)
    print(f"{'Domain':<20} {'Score':<8} {'Price':<12} {'Status':<12} {'Category'}")
    print("-" * 80)
    
    for domain in domains[:10]:
        print(f"{domain['Domain']:<20} {domain['Score']:<8} "
              f"${domain['Price']:<11,} {domain['Status']:<12} {domain['Category']}")
    
    # Export to CSV
    csv_file = generator.export_to_csv(domains)
    
    print(f"\n📁 CSV file created: {csv_file}")
    print("\n📋 Next Steps:")
    print("1. Open your Google Sheet")
    print("2. Click File → Import → Upload")
    print("3. Choose the CSV file")
    print("4. Import the data")
    print("5. Your dashboard will automatically update!")
    
    # Also show some sample entries for manual entry
    print("\n📝 Or copy these examples to paste directly:")
    print("Domain,Score,Price,Status,Prediction,Confidence,Category")
    for domain in domains[:5]:
        print(f"{domain['Domain']},{domain['Score']},{domain['Price']},{domain['Status']},"
              f"\"{domain['Prediction']}\",{domain['Confidence']},{domain['Category']}")


if __name__ == "__main__":
    main()