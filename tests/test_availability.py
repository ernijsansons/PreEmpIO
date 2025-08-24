"""Tests for availability checking system"""

import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, Mock, patch

import pytest

from src.availability.domain_checker import (
    DomainAvailabilityChecker,
    DomainCheckResult,
    NamecheapAdapter,
    GoDaddyAdapter,
    WHOISChecker
)
from src.availability.social_checker import (
    SocialMediaChecker,
    SocialCheckResult,
    TwitterChecker,
    GitHubChecker
)
from src.availability.engine import AvailabilityEngine, AvailabilityReport


class TestDomainCheckResult:
    """Test DomainCheckResult dataclass"""
    
    def test_domain_check_result_creation(self):
        """Test creating domain check result"""
        result = DomainCheckResult(
            domain="example.com",
            tld=".com",
            available=True,
            registrar="Namecheap",
            price=12.99,
            premium=False
        )
        
        assert result.domain == "example.com"
        assert result.tld == ".com"
        assert result.available is True
        assert result.price == 12.99
        assert result.premium is False
        assert result.error is None
        assert isinstance(result.checked_at, datetime)


class TestNamecheapAdapter:
    """Test Namecheap adapter"""
    
    @pytest.mark.asyncio
    async def test_namecheap_disabled_without_api_key(self):
        """Test that Namecheap is disabled without API key"""
        adapter = NamecheapAdapter()
        adapter.api_key = None  # Ensure no API key
        
        result = await adapter.check_availability("test.com")
        
        assert not result.available
        assert result.error == "Namecheap API not configured"
    
    @pytest.mark.asyncio
    async def test_namecheap_api_call(self):
        """Test Namecheap API call structure"""
        adapter = NamecheapAdapter()
        adapter.api_user = "testuser"
        adapter.api_key = "testkey"
        adapter.client_ip = "127.0.0.1"
        adapter.enabled = True
        
        # Mock aiohttp response
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = Mock()
            mock_response.status = 200
            mock_response.text = AsyncMock(return_value='Available="true" Price="12.99"')
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            result = await adapter.check_availability("test.com")
            
            assert result.available is True
            assert result.price == 12.99
            assert result.registrar == "Namecheap"
    
    def test_extract_tld(self):
        """Test TLD extraction"""
        adapter = NamecheapAdapter()
        
        assert adapter._extract_tld("example.com") == ".com"
        assert adapter._extract_tld("example.co.uk") == ".co.uk"
        assert adapter._extract_tld("example") == ""


class TestWHOISChecker:
    """Test WHOIS checker"""
    
    @pytest.mark.asyncio
    async def test_whois_dns_fallback(self):
        """Test WHOIS falls back to DNS when WHOIS fails"""
        checker = WHOISChecker()
        
        # Mock DNS resolver to raise NXDOMAIN (domain doesn't exist)
        with patch('dns.resolver.Resolver') as mock_resolver:
            mock_resolver.return_value.resolve.side_effect = Exception("NXDOMAIN")
            
            # Also mock python_whois to fail
            with patch('python_whois.whois', side_effect=Exception("WHOIS failed")):
                result = await checker.check_availability("nonexistent12345.com")
                
                # Should fall back to DNS check
                assert result.registrar == "WHOIS"


class TestSocialCheckResult:
    """Test SocialCheckResult dataclass"""
    
    def test_social_check_result_creation(self):
        """Test creating social check result"""
        result = SocialCheckResult(
            platform="Twitter/X",
            handle="testhandle",
            available=False,
            url="https://x.com/testhandle",
            followers=1000,
            verified=True
        )
        
        assert result.platform == "Twitter/X"
        assert result.handle == "testhandle"
        assert result.available is False
        assert result.followers == 1000
        assert result.verified is True
        assert isinstance(result.checked_at, datetime)


class TestTwitterChecker:
    """Test Twitter/X checker"""
    
    def test_sanitize_handle(self):
        """Test handle sanitization"""
        checker = TwitterChecker()
        
        assert checker.sanitize_handle("Test-Handle") == "testhandle"
        assert checker.sanitize_handle("test_handle") == "test_handle"
        assert checker.sanitize_handle("test.handle") == "testhandle"
        assert checker.sanitize_handle("Test123") == "test123"
    
    @pytest.mark.asyncio
    async def test_twitter_check_length_validation(self):
        """Test Twitter handle length validation"""
        checker = TwitterChecker()
        
        # Too long (>15 chars)
        result = await checker.check_availability("verylonghandlethatexceedslimit")
        assert not result.available
        assert "length" in result.error.lower()
        
        # Valid length
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = Mock()
            mock_response.status = 404  # Available
            mock_session.return_value.__aenter__.return_value.head.return_value.__aenter__.return_value = mock_response
            
            result = await checker.check_availability("validhandle")
            # Would be available if not mocked
    
    @pytest.mark.asyncio
    async def test_twitter_availability_check(self):
        """Test Twitter availability checking"""
        checker = TwitterChecker()
        
        with patch('aiohttp.ClientSession') as mock_session:
            # Test available handle (404 response)
            mock_response = Mock()
            mock_response.status = 404
            mock_session.return_value.__aenter__.return_value.head.return_value.__aenter__.return_value = mock_response
            
            result = await checker.check_availability("available")
            assert result.available is True
            assert result.url is None
            
            # Test taken handle (200 response)
            mock_response.status = 200
            result = await checker.check_availability("taken")
            assert result.available is False
            assert result.url == "https://x.com/taken"


class TestGitHubChecker:
    """Test GitHub checker"""
    
    def test_github_username_validation(self):
        """Test GitHub username format validation"""
        checker = GitHubChecker()
        
        # Valid usernames
        assert checker.sanitize_handle("valid-user") == "validuser"
        assert checker.sanitize_handle("user123") == "user123"
        
    @pytest.mark.asyncio
    async def test_github_api_check(self):
        """Test GitHub API checking"""
        checker = GitHubChecker()
        
        with patch('aiohttp.ClientSession') as mock_session:
            # Available username (404)
            mock_response = Mock()
            mock_response.status = 404
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            result = await checker.check_availability("availableuser")
            assert result.available is True
            
            # Taken username (200) with user data
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value={"followers": 42})
            
            result = await checker.check_availability("takenuser")
            assert result.available is False
            assert result.followers == 42


class TestSocialMediaChecker:
    """Test main social media checker"""
    
    def test_initialization(self):
        """Test social media checker initialization"""
        checker = SocialMediaChecker()
        
        assert len(checker.checkers) >= 8  # At least 8 platforms
        assert "twitter" in checker.checkers
        assert "github" in checker.checkers
        assert "instagram" in checker.checkers
    
    @pytest.mark.asyncio
    async def test_check_handle_single_platform(self):
        """Test checking single handle on specific platforms"""
        checker = SocialMediaChecker()
        
        # Mock the twitter checker
        mock_twitter_result = SocialCheckResult(
            platform="Twitter/X",
            handle="test",
            available=True
        )
        
        checker.checkers["twitter"].check_availability = AsyncMock(return_value=mock_twitter_result)
        
        results = await checker.check_handle("test", platforms=["twitter"])
        
        assert len(results) == 1
        assert "twitter" in results
        assert results["twitter"].available is True
    
    @pytest.mark.asyncio
    async def test_check_multiple_handles(self):
        """Test checking multiple handles"""
        checker = SocialMediaChecker()
        
        # Mock all checkers
        for platform, platform_checker in checker.checkers.items():
            platform_checker.check_availability = AsyncMock(
                return_value=SocialCheckResult(
                    platform=platform,
                    handle="test",
                    available=True
                )
            )
        
        results = await checker.check_multiple_handles(
            ["test1", "test2"],
            platforms=["twitter", "github"]
        )
        
        assert len(results) == 2
        assert "test1" in results
        assert "test2" in results
        assert len(results["test1"]) == 2
        assert results["test1"]["twitter"].available is True
    
    def test_platform_requirements(self):
        """Test getting platform requirements"""
        checker = SocialMediaChecker()
        reqs = checker.get_platform_requirements()
        
        assert "twitter" in reqs
        assert reqs["twitter"]["max_length"] == 15
        assert reqs["github"]["max_length"] == 39
        assert reqs["instagram"]["max_length"] == 30
    
    def test_suggest_platform_specific_handles(self):
        """Test platform-specific handle suggestions"""
        checker = SocialMediaChecker()
        suggestions = checker.suggest_platform_specific_handles("verylongbrandname")
        
        # Should have suggestions for each platform
        assert len(suggestions) >= 8
        
        # Twitter suggestions should be <= 15 chars
        for twitter_suggestion in suggestions.get("twitter", []):
            assert len(twitter_suggestion) <= 15
        
        # Should include variations
        assert any("hq" in s for s in suggestions.get("twitter", []))


class TestAvailabilityReport:
    """Test AvailabilityReport dataclass"""
    
    def test_availability_report_properties(self):
        """Test availability report properties"""
        domains = {
            ".com": DomainCheckResult("test.com", ".com", True, "Namecheap"),
            ".io": DomainCheckResult("test.io", ".io", False, "Namecheap")
        }
        
        social = {
            "twitter": SocialCheckResult("Twitter/X", "test", True),
            "instagram": SocialCheckResult("Instagram", "test", True),
            "github": SocialCheckResult("GitHub", "test", False)
        }
        
        report = AvailabilityReport(
            name="test",
            domains=domains,
            social=social,
            overall_availability=0.75,
            best_available_domains=[".com"],
            best_available_social=["twitter", "instagram"],
            recommendations=[]
        )
        
        assert report.has_premium_domains is True  # .com is available
        assert report.has_key_social is True  # 2/3 key platforms available
        assert report.investment_score > 0.75  # Should have bonuses


class TestAvailabilityEngine:
    """Test main availability engine"""
    
    def test_engine_initialization(self):
        """Test engine initialization"""
        engine = AvailabilityEngine()
        
        assert engine.domain_checker is not None
        assert engine.social_checker is not None
        assert len(engine.default_tlds) > 0
        assert len(engine.premium_tlds) > 0
    
    @pytest.mark.asyncio
    async def test_check_availability(self):
        """Test complete availability check"""
        engine = AvailabilityEngine()
        
        # Mock domain checker
        domain_results = {
            "test": {
                ".com": DomainCheckResult("test.com", ".com", True, "Test"),
                ".io": DomainCheckResult("test.io", ".io", False, "Test")
            }
        }
        engine.domain_checker.check_domains = AsyncMock(return_value=domain_results)
        
        # Mock social checker
        social_results = {
            "test": {
                "twitter": SocialCheckResult("Twitter", "test", True),
                "github": SocialCheckResult("GitHub", "test", False)
            }
        }
        engine.social_checker.check_multiple_handles = AsyncMock(return_value=social_results)
        
        reports = await engine.check_availability(["test"], tlds=[".com", ".io"])
        
        assert len(reports) == 1
        assert "test" in reports
        
        report = reports["test"]
        assert report.name == "test"
        assert report.domains[".com"].available is True
        assert report.social["twitter"].available is True
        assert report.overall_availability > 0
        assert len(report.recommendations) > 0
    
    def test_calculate_availability_score(self):
        """Test availability score calculation"""
        engine = AvailabilityEngine()
        
        domains = {
            ".com": DomainCheckResult("test.com", ".com", True, "Test"),
            ".io": DomainCheckResult("test.io", ".io", True, "Test"),
            ".xyz": DomainCheckResult("test.xyz", ".xyz", False, "Test")
        }
        
        social = {
            "twitter": SocialCheckResult("Twitter", "test", True),
            "instagram": SocialCheckResult("Instagram", "test", True),
            "github": SocialCheckResult("GitHub", "test", False)
        }
        
        score = engine._calculate_availability_score(domains, social)
        
        assert 0 <= score <= 1
        assert score > 0.5  # Should be relatively high with .com and twitter available
    
    def test_find_best_domains(self):
        """Test finding best available domains"""
        engine = AvailabilityEngine()
        
        domains = {
            ".xyz": DomainCheckResult("test.xyz", ".xyz", True, "Test"),
            ".com": DomainCheckResult("test.com", ".com", True, "Test"),
            ".io": DomainCheckResult("test.io", ".io", False, "Test"),
            ".app": DomainCheckResult("test.app", ".app", True, "Test")
        }
        
        best = engine._find_best_domains(domains)
        
        assert best[0] == ".com"  # .com should be first
        assert ".xyz" in best
        assert ".app" in best
        assert ".io" not in best  # Not available
    
    def test_generate_recommendations(self):
        """Test recommendation generation"""
        engine = AvailabilityEngine()
        
        # Scenario 1: .com available
        domains = {".com": DomainCheckResult("test.com", ".com", True, "Test")}
        social = {}
        
        recs = engine._generate_recommendations("test", domains, social)
        assert any("com immediately" in r for r in recs)
        
        # Scenario 2: Multiple premium TLDs available
        domains = {
            ".com": DomainCheckResult("test.com", ".com", True, "Test"),
            ".ai": DomainCheckResult("test.ai", ".ai", True, "Test"),
            ".io": DomainCheckResult("test.io", ".io", True, "Test")
        }
        
        recs = engine._generate_recommendations("test", domains, social)
        assert any("Multiple premium" in r for r in recs)
    
    def test_generate_smart_variations(self):
        """Test smart variation generation"""
        engine = AvailabilityEngine()
        
        variations = engine._generate_smart_variations("test")
        
        assert "gettest" in variations
        assert "testapp" in variations
        assert "mytest" in variations
        assert "testhq" in variations
        
        # Should limit length
        long_variations = engine._generate_smart_variations("verylongname")
        assert all(len(v) <= 15 for v in long_variations)
    
    @pytest.mark.asyncio
    async def test_find_perfect_match(self):
        """Test finding perfect match names"""
        engine = AvailabilityEngine()
        
        # Mock availability checks
        mock_reports = {
            "test": AvailabilityReport(
                name="test",
                domains={},
                social={},
                overall_availability=0.9,
                best_available_domains=[],
                best_available_social=[],
                recommendations=[]
            ),
            "testapp": AvailabilityReport(
                name="testapp",
                domains={},
                social={},
                overall_availability=0.85,
                best_available_domains=[],
                best_available_social=[],
                recommendations=[]
            )
        }
        
        engine.check_availability = AsyncMock(return_value=mock_reports)
        
        perfect = await engine.find_perfect_match(["test"], min_availability=0.8)
        
        assert len(perfect) == 2
        assert perfect[0].name == "test"  # Higher score first
        assert perfect[1].name == "testapp"