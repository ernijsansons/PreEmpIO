"""Main availability engine that combines domain and social checking"""

import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple

from loguru import logger

from ..config import settings
from ..utils import PerformanceTimer
from .domain_checker import DomainAvailabilityChecker, DomainCheckResult
from .social_checker import SocialMediaChecker, SocialCheckResult
from .free_checkers import HybridFreeChecker


@dataclass
class AvailabilityReport:
    """Complete availability report for a name"""
    name: str
    domains: Dict[str, DomainCheckResult]
    social: Dict[str, SocialCheckResult]
    overall_availability: float
    best_available_domains: List[str]
    best_available_social: List[str]
    recommendations: List[str]
    checked_at: datetime = None
    
    def __post_init__(self):
        if self.checked_at is None:
            self.checked_at = datetime.utcnow()
    
    @property
    def has_premium_domains(self) -> bool:
        """Check if any premium TLDs are available"""
        premium_tlds = [".com", ".io", ".ai", ".app", ".dev"]
        for tld in premium_tlds:
            if tld in self.domains and self.domains[tld].available:
                return True
        return False
    
    @property
    def has_key_social(self) -> bool:
        """Check if key social platforms are available"""
        key_platforms = ["twitter", "instagram", "github"]
        available_count = sum(
            1 for platform in key_platforms
            if platform in self.social and self.social[platform].available
        )
        return available_count >= 2
    
    @property
    def investment_score(self) -> float:
        """Calculate investment potential (0-1)"""
        score = self.overall_availability
        
        # Bonus for premium domains
        if self.has_premium_domains:
            score *= 1.2
        
        # Bonus for key social platforms
        if self.has_key_social:
            score *= 1.1
        
        # Penalty if .com is taken
        if ".com" in self.domains and not self.domains[".com"].available:
            score *= 0.8
        
        return min(1.0, score)


class AvailabilityEngine:
    """Orchestrates domain and social media availability checking"""
    
    def __init__(self):
        self.domain_checker = DomainAvailabilityChecker()
        self.social_checker = SocialMediaChecker()
        self.free_checker = HybridFreeChecker()
        self.default_tlds = settings.default_tlds
        self.premium_tlds = settings.premium_tlds
        self.use_free_apis_only = settings.use_free_apis_only
        self.smart_checking_threshold = settings.smart_checking_threshold
    
    async def check_availability(self,
                               names: List[str],
                               tlds: Optional[List[str]] = None,
                               social_platforms: Optional[List[str]] = None,
                               detailed: bool = True,
                               score_threshold: Optional[float] = None) -> Dict[str, AvailabilityReport]:
        """
        Check complete availability for names
        
        Args:
            names: List of names to check
            tlds: TLDs to check (None = use defaults)
            social_platforms: Social platforms to check (None = all)
            detailed: Include detailed analysis and recommendations
            score_threshold: Override smart checking threshold
        
        Returns:
            Dict mapping name to availability report
        """
        if tlds is None:
            tlds = self.default_tlds
        
        if score_threshold is None:
            score_threshold = self.smart_checking_threshold
        
        reports = {}
        
        with PerformanceTimer(f"Checking availability for {len(names)} names"):
            # If using free APIs only, check with free checker first
            if self.use_free_apis_only or settings.enable_paid_domain_checking is False:
                logger.info("Using free domain checking APIs")
                
                # Create domain list
                domains_to_check = []
                for name in names:
                    for tld in tlds:
                        domains_to_check.append(f"{name}{tld}")
                
                # Check with free checker
                free_results = await self.free_checker.check_batch(domains_to_check)
                
                # Convert to domain results format
                domain_results = {}
                for name in names:
                    domain_results[name] = {}
                    for tld in tlds:
                        domain = f"{name}{tld}"
                        for result in free_results:
                            if result.domain == domain:
                                domain_results[name][tld] = DomainCheckResult(
                                    name=name,
                                    tld=tld,
                                    available=result.available if result.available is not None else False,
                                    price=None,
                                    error=result.error,
                                    registrar="free_check",
                                    metadata=result.metadata
                                )
                                break
                
                # Still use regular social checking (most are free)
                social_results = await self.social_checker.check_multiple_handles(names, social_platforms)
                
            else:
                # Normal paid API checking
                domain_task = self.domain_checker.check_domains(names, tlds)
                social_task = self.social_checker.check_multiple_handles(names, social_platforms)
                
                domain_results, social_results = await asyncio.gather(domain_task, social_task)
            
            # Create reports
            for name in names:
                domains = domain_results.get(name, {})
                social = social_results.get(name, {})
                
                # Calculate overall availability
                availability = self._calculate_availability_score(domains, social)
                
                # Find best options
                best_domains = self._find_best_domains(domains)
                best_social = self._find_best_social(social)
                
                # Generate recommendations
                recommendations = []
                if detailed:
                    recommendations = self._generate_recommendations(name, domains, social)
                
                report = AvailabilityReport(
                    name=name,
                    domains=domains,
                    social=social,
                    overall_availability=availability,
                    best_available_domains=best_domains,
                    best_available_social=best_social,
                    recommendations=recommendations
                )
                
                reports[name] = report
        
        return reports
    
    async def find_perfect_match(self,
                               base_names: List[str],
                               min_availability: float = 0.8) -> List[AvailabilityReport]:
        """
        Find names with high availability across domains and social
        
        Args:
            base_names: Base names to check and vary
            min_availability: Minimum overall availability score
        
        Returns:
            List of high-availability options
        """
        # Generate variations
        all_names = set(base_names)
        for name in base_names:
            variations = self._generate_smart_variations(name)
            all_names.update(variations)
        
        # Check availability
        reports = await self.check_availability(
            list(all_names),
            tlds=self.premium_tlds,
            detailed=True
        )
        
        # Filter by availability
        perfect_matches = [
            report for report in reports.values()
            if report.overall_availability >= min_availability
        ]
        
        # Sort by investment score
        perfect_matches.sort(key=lambda r: r.investment_score, reverse=True)
        
        return perfect_matches
    
    async def bulk_check(self,
                        names: List[str],
                        batch_size: int = 100) -> Dict[str, AvailabilityReport]:
        """
        Check large number of names in batches
        
        Args:
            names: List of names to check
            batch_size: Size of each batch
        
        Returns:
            Complete results
        """
        all_reports = {}
        
        for i in range(0, len(names), batch_size):
            batch = names[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1}/{(len(names) + batch_size - 1)//batch_size}")
            
            batch_reports = await self.check_availability(
                batch,
                tlds=[".com", ".io", ".ai"],  # Limited TLDs for bulk
                social_platforms=["twitter", "instagram", "github"],  # Key platforms only
                detailed=False
            )
            
            all_reports.update(batch_reports)
        
        return all_reports
    
    def _calculate_availability_score(self,
                                    domains: Dict[str, DomainCheckResult],
                                    social: Dict[str, SocialCheckResult]) -> float:
        """Calculate overall availability score (0-1)"""
        # Domain availability (weighted by TLD importance)
        domain_weights = {
            ".com": 0.3,
            ".io": 0.15,
            ".ai": 0.15,
            ".app": 0.1,
            ".dev": 0.1,
            ".tech": 0.05,
            ".cloud": 0.05,
        }
        
        domain_score = 0
        total_domain_weight = 0
        
        for tld, result in domains.items():
            weight = domain_weights.get(tld, 0.02)
            total_domain_weight += weight
            if result.available and not result.error:
                domain_score += weight
        
        if total_domain_weight > 0:
            domain_score /= total_domain_weight
        
        # Social availability (weighted by platform importance)
        social_weights = {
            "twitter": 0.25,
            "instagram": 0.2,
            "github": 0.15,
            "youtube": 0.1,
            "tiktok": 0.1,
            "linkedin": 0.1,
            "reddit": 0.05,
            "facebook": 0.05
        }
        
        social_score = 0
        total_social_weight = 0
        
        for platform, result in social.items():
            weight = social_weights.get(platform, 0.05)
            total_social_weight += weight
            if result.available and not result.error:
                social_score += weight
        
        if total_social_weight > 0:
            social_score /= total_social_weight
        
        # Combined score (60% domain, 40% social)
        overall = 0.6 * domain_score + 0.4 * social_score
        
        return overall
    
    def _find_best_domains(self, domains: Dict[str, DomainCheckResult]) -> List[str]:
        """Find the best available domains"""
        available = []
        
        # Priority order
        priority_tlds = [".com", ".ai", ".io", ".app", ".dev", ".tech", ".cloud", ".xyz"]
        
        for tld in priority_tlds:
            if tld in domains and domains[tld].available and not domains[tld].error:
                available.append(tld)
        
        # Add any other available TLDs
        for tld, result in domains.items():
            if result.available and not result.error and tld not in available:
                available.append(tld)
        
        return available[:5]  # Top 5
    
    def _find_best_social(self, social: Dict[str, SocialCheckResult]) -> List[str]:
        """Find the best available social platforms"""
        available = []
        
        # Priority order
        priority_platforms = ["twitter", "instagram", "github", "youtube", "tiktok", "linkedin"]
        
        for platform in priority_platforms:
            if platform in social and social[platform].available and not social[platform].error:
                available.append(platform)
        
        # Add any other available platforms
        for platform, result in social.items():
            if result.available and not result.error and platform not in available:
                available.append(platform)
        
        return available
    
    def _generate_recommendations(self,
                                name: str,
                                domains: Dict[str, DomainCheckResult],
                                social: Dict[str, SocialCheckResult]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Domain recommendations
        com_available = domains.get(".com", DomainCheckResult("", ".com", False, "")).available
        
        if com_available:
            recommendations.append("🎯 Register .com immediately - this is the gold standard")
        else:
            if domains.get(".io", DomainCheckResult("", ".io", False, "")).available:
                recommendations.append("💡 Consider .io as a strong tech-focused alternative to .com")
            if domains.get(".ai", DomainCheckResult("", ".ai", False, "")).available:
                recommendations.append("🤖 .ai domain available - perfect for AI/ML projects")
        
        # Check for premium domain opportunities
        premium_available = [
            tld for tld in [".com", ".ai", ".io", ".app"]
            if domains.get(tld, DomainCheckResult("", tld, False, "")).available
        ]
        
        if len(premium_available) >= 3:
            recommendations.append("🌟 Multiple premium TLDs available - rare opportunity!")
        
        # Social recommendations
        key_social_available = [
            p for p in ["twitter", "instagram", "github"]
            if social.get(p, SocialCheckResult(p, "", False)).available
        ]
        
        if len(key_social_available) == 3:
            recommendations.append("✨ All key social platforms available - secure them now")
        elif len(key_social_available) == 0:
            recommendations.append("⚠️ Key social handles taken - consider variations")
        
        # Specific platform recommendations
        if social.get("twitter", SocialCheckResult("twitter", "", False)).available:
            recommendations.append("🐦 Twitter/X handle available - crucial for brand visibility")
        
        if social.get("github", SocialCheckResult("github", "", False)).available:
            recommendations.append("💻 GitHub username available - important for tech credibility")
        
        # Investment recommendation
        availability_score = self._calculate_availability_score(domains, social)
        
        if availability_score >= 0.8:
            recommendations.append("🚀 HIGH PRIORITY: Excellent availability - act fast!")
        elif availability_score >= 0.6:
            recommendations.append("👍 Good availability - worth securing")
        elif availability_score >= 0.4:
            recommendations.append("🤔 Mixed availability - evaluate alternatives")
        else:
            recommendations.append("🔍 Limited availability - consider variations")
        
        return recommendations
    
    def _generate_smart_variations(self, base_name: str) -> List[str]:
        """Generate smart variations of a name"""
        variations = []
        
        # Prefixes
        tech_prefixes = ["get", "try", "use", "my", "the", "go"]
        for prefix in tech_prefixes:
            variations.append(f"{prefix}{base_name}")
        
        # Suffixes  
        tech_suffixes = ["app", "hq", "hub", "lab", "ai", "io", "dev", "tech"]
        for suffix in tech_suffixes:
            variations.append(f"{base_name}{suffix}")
        
        # Industry specific
        if any(term in base_name.lower() for term in ["ai", "ml", "data"]):
            variations.extend([f"{base_name}tech", f"{base_name}labs", f"smart{base_name}"])
        
        # Remove too long variations
        return [v for v in variations if len(v) <= 15][:20]
    
    def get_statistics(self) -> Dict[str, any]:
        """Get checking statistics"""
        return {
            "domain_cache_stats": self.domain_checker.get_cache_stats(),
            "supported_tlds": len(settings.all_tlds),
            "supported_social_platforms": len(self.social_checker.checkers),
            "default_tlds": self.default_tlds,
            "premium_tlds": self.premium_tlds
        }
    
    async def analyze_portfolio_opportunity(self,
                                          base_term: str,
                                          budget: float = 1000.0) -> Dict[str, any]:
        """
        Analyze portfolio opportunity for a term
        
        Args:
            base_term: Base term to analyze
            budget: Available budget in USD
        
        Returns:
            Portfolio analysis with recommendations
        """
        # Generate comprehensive name set
        names = [base_term]
        names.extend(self._generate_smart_variations(base_term))
        
        # Check availability
        reports = await self.check_availability(names, tlds=self.premium_tlds)
        
        # Analyze opportunities
        opportunities = []
        total_cost = 0
        
        for name, report in reports.items():
            if report.overall_availability >= 0.7:
                # Estimate costs
                domain_costs = sum(
                    result.price or 20  # Default $20 if price unknown
                    for result in report.domains.values()
                    if result.available
                )
                
                if total_cost + domain_costs <= budget:
                    opportunities.append({
                        "name": name,
                        "score": report.investment_score,
                        "estimated_cost": domain_costs,
                        "available_domains": report.best_available_domains,
                        "available_social": report.best_available_social
                    })
                    total_cost += domain_costs
        
        # Sort by score
        opportunities.sort(key=lambda x: x["score"], reverse=True)
        
        return {
            "base_term": base_term,
            "total_opportunities": len(opportunities),
            "estimated_total_cost": total_cost,
            "budget_utilization": total_cost / budget * 100,
            "top_opportunities": opportunities[:10],
            "portfolio_recommendation": self._generate_portfolio_recommendation(opportunities, budget)
        }
    
    def _generate_portfolio_recommendation(self,
                                         opportunities: List[Dict],
                                         budget: float) -> str:
        """Generate portfolio investment recommendation"""
        if not opportunities:
            return "❌ No viable opportunities found. Consider different terms."
        
        if len(opportunities) >= 10:
            return "🔥 STRONG BUY: Multiple high-quality opportunities available. Build a defensive portfolio."
        elif len(opportunities) >= 5:
            return "✅ RECOMMENDED: Good selection available. Secure top picks immediately."
        elif len(opportunities) >= 3:
            return "👍 MODERATE: Limited but quality options. Act quickly on best names."
        else:
            return "⚠️ LIMITED: Few opportunities. Consider broader search or variations."
    
    async def smart_check_availability(self,
                                     names: List[str],
                                     scoring_function=None,
                                     min_score_for_paid_check: Optional[float] = None) -> Dict[str, AvailabilityReport]:
        """
        Smart availability checking: Use free APIs first, then paid APIs only for high-scoring names
        
        Args:
            names: Names to check
            scoring_function: Custom scoring function (name -> score)
            min_score_for_paid_check: Minimum score to use paid APIs
        
        Returns:
            Dict mapping name to availability report
        """
        if min_score_for_paid_check is None:
            min_score_for_paid_check = self.smart_checking_threshold
        
        logger.info(f"Smart checking {len(names)} names (threshold: {min_score_for_paid_check})")
        
        # Phase 1: Free checking for all names
        logger.info("Phase 1: Free API checking for all names")
        initial_reports = await self.check_availability(
            names,
            tlds=[".com", ".io", ".ai"],  # Key TLDs only
            social_platforms=["twitter", "instagram", "github"],
            detailed=False
        )
        
        # Phase 2: Score names
        high_value_names = []
        
        if scoring_function:
            # Use custom scoring
            for name in names:
                score = scoring_function(name)
                if score >= min_score_for_paid_check:
                    high_value_names.append(name)
        else:
            # Use availability-based scoring
            for name, report in initial_reports.items():
                if report.overall_availability >= min_score_for_paid_check:
                    high_value_names.append(name)
        
        logger.info(f"Phase 2: Found {len(high_value_names)} high-value names for paid checking")
        
        # Phase 3: Paid API checking for high-value names only
        if high_value_names and not self.use_free_apis_only:
            logger.info(f"Phase 3: Paid API checking for {len(high_value_names)} high-value names")
            
            # Temporarily disable free-only mode
            original_setting = settings.use_free_apis_only
            settings.use_free_apis_only = False
            
            try:
                detailed_reports = await self.check_availability(
                    high_value_names,
                    tlds=self.premium_tlds,  # All premium TLDs
                    social_platforms=None,  # All platforms
                    detailed=True
                )
                
                # Update initial reports with detailed data
                initial_reports.update(detailed_reports)
                
            finally:
                settings.use_free_apis_only = original_setting
        
        return initial_reports