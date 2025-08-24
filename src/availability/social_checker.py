"""Social media handle availability checking"""

import asyncio
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Set

import aiohttp
from loguru import logger

from ..config import settings
from ..utils import AsyncNetworkClient, PerformanceTimer


@dataclass
class SocialCheckResult:
    """Result of social media handle check"""
    platform: str
    handle: str
    available: bool
    url: Optional[str] = None
    followers: Optional[int] = None
    verified: bool = False
    error: Optional[str] = None
    checked_at: datetime = None
    
    def __post_init__(self):
        if self.checked_at is None:
            self.checked_at = datetime.utcnow()


class SocialPlatformChecker:
    """Base class for social platform checkers"""
    
    def __init__(self, name: str, base_url: str):
        self.name = name
        self.base_url = base_url
        self.rate_limit = 10  # requests per second
        
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check if handle is available"""
        raise NotImplementedError
    
    def sanitize_handle(self, handle: str) -> str:
        """Sanitize handle for the platform"""
        # Remove special characters, keep alphanumeric and underscore
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '', handle)
        return sanitized.lower()


class TwitterChecker(SocialPlatformChecker):
    """Twitter/X handle checker"""
    
    def __init__(self):
        super().__init__("Twitter/X", "https://x.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check Twitter/X handle availability"""
        handle = self.sanitize_handle(handle)
        
        if not handle or len(handle) > 15:  # Twitter limit
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid handle length"
            )
        
        url = f"{self.base_url}/{handle}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.head(url, allow_redirects=True, timeout=5) as response:
                    # 404 means available, 200 means taken
                    available = response.status == 404
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None
                    )
        
        except asyncio.TimeoutError:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Timeout checking availability"
            )
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class InstagramChecker(SocialPlatformChecker):
    """Instagram handle checker"""
    
    def __init__(self):
        super().__init__("Instagram", "https://instagram.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check Instagram handle availability"""
        handle = self.sanitize_handle(handle)
        
        if not handle or len(handle) > 30:  # Instagram limit
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid handle length"
            )
        
        url = f"{self.base_url}/{handle}/"
        
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, allow_redirects=True, timeout=5) as response:
                    # Instagram returns 404 for available handles
                    available = response.status == 404
                    
                    # Try to extract follower count if taken
                    followers = None
                    if not available and response.status == 200:
                        try:
                            text = await response.text()
                            # Look for follower count in meta tags
                            match = re.search(r'(\d+(?:,\d+)*)\s*Followers', text)
                            if match:
                                followers = int(match.group(1).replace(',', ''))
                        except:
                            pass
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None,
                        followers=followers
                    )
        
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class TikTokChecker(SocialPlatformChecker):
    """TikTok handle checker"""
    
    def __init__(self):
        super().__init__("TikTok", "https://www.tiktok.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check TikTok handle availability"""
        handle = self.sanitize_handle(handle)
        
        if not handle or len(handle) < 2 or len(handle) > 24:  # TikTok limits
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid handle length"
            )
        
        url = f"{self.base_url}/@{handle}"
        
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, allow_redirects=True, timeout=8) as response:
                    text = await response.text()
                    
                    # TikTok shows "Couldn't find this account" for available handles
                    available = "couldn't find this account" in text.lower() or response.status == 404
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None
                    )
        
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class YouTubeChecker(SocialPlatformChecker):
    """YouTube handle checker"""
    
    def __init__(self):
        super().__init__("YouTube", "https://www.youtube.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check YouTube handle availability"""
        handle = self.sanitize_handle(handle)
        
        if not handle or len(handle) < 3 or len(handle) > 30:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid handle length"
            )
        
        # YouTube uses @ handles now
        url = f"{self.base_url}/@{handle}"
        
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, allow_redirects=True, timeout=8) as response:
                    # YouTube returns 404 for non-existent channels
                    available = response.status == 404
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None
                    )
        
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class GitHubChecker(SocialPlatformChecker):
    """GitHub username checker"""
    
    def __init__(self):
        super().__init__("GitHub", "https://github.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check GitHub username availability"""
        handle = self.sanitize_handle(handle)
        
        # GitHub username rules
        if not handle or not re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9-]){0,37}[a-zA-Z0-9]$', handle):
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid GitHub username format"
            )
        
        url = f"{self.base_url}/{handle}"
        
        try:
            headers = {"Accept": "application/json"}
            if settings.github_token:
                headers["Authorization"] = f"token {settings.github_token}"
            
            async with aiohttp.ClientSession() as session:
                # Use API endpoint for more reliable checking
                api_url = f"https://api.github.com/users/{handle}"
                
                async with session.get(api_url, headers=headers, timeout=5) as response:
                    available = response.status == 404
                    
                    user_data = None
                    if not available and response.status == 200:
                        user_data = await response.json()
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None,
                        followers=user_data.get("followers") if user_data else None
                    )
        
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class LinkedInChecker(SocialPlatformChecker):
    """LinkedIn company page checker"""
    
    def __init__(self):
        super().__init__("LinkedIn", "https://www.linkedin.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check LinkedIn company page availability"""
        handle = self.sanitize_handle(handle)
        
        if not handle or len(handle) < 3:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid handle length"
            )
        
        url = f"{self.base_url}/company/{handle}"
        
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, allow_redirects=True, timeout=8) as response:
                    # LinkedIn returns 404 or redirects to search for non-existent pages
                    available = response.status == 404 or "search" in str(response.url)
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None
                    )
        
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class RedditChecker(SocialPlatformChecker):
    """Reddit username/subreddit checker"""
    
    def __init__(self):
        super().__init__("Reddit", "https://www.reddit.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check Reddit username availability"""
        handle = self.sanitize_handle(handle)
        
        if not handle or len(handle) < 3 or len(handle) > 20:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid handle length"
            )
        
        # Check username
        url = f"{self.base_url}/user/{handle}"
        
        try:
            headers = {
                "User-Agent": "DomainRadar/1.0"
            }
            
            async with aiohttp.ClientSession() as session:
                # Check both username and subreddit
                user_url = f"{self.base_url}/user/{handle}.json"
                
                async with session.get(user_url, headers=headers, timeout=5) as response:
                    available = response.status == 404
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None
                    )
        
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class FacebookChecker(SocialPlatformChecker):
    """Facebook page checker"""
    
    def __init__(self):
        super().__init__("Facebook", "https://www.facebook.com")
    
    async def check_availability(self, handle: str) -> SocialCheckResult:
        """Check Facebook page availability"""
        handle = self.sanitize_handle(handle)
        
        if not handle or len(handle) < 5:  # Facebook minimum
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error="Invalid handle length"
            )
        
        url = f"{self.base_url}/{handle}"
        
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, allow_redirects=True, timeout=8) as response:
                    text = await response.text()
                    
                    # Facebook shows "This content isn't available" for non-existent pages
                    available = "this content isn't available" in text.lower() or response.status == 404
                    
                    return SocialCheckResult(
                        platform=self.name,
                        handle=handle,
                        available=available,
                        url=url if not available else None
                    )
        
        except Exception as e:
            return SocialCheckResult(
                platform=self.name,
                handle=handle,
                available=False,
                error=str(e)
            )


class SocialMediaChecker:
    """Main social media availability checker"""
    
    def __init__(self):
        self.checkers = self._initialize_checkers()
        self.cache = {}
        self.cache_ttl = 3600  # 1 hour
    
    def _initialize_checkers(self) -> Dict[str, SocialPlatformChecker]:
        """Initialize all platform checkers"""
        checkers = {
            "twitter": TwitterChecker(),
            "instagram": InstagramChecker(),
            "tiktok": TikTokChecker(),
            "youtube": YouTubeChecker(),
            "github": GitHubChecker(),
            "linkedin": LinkedInChecker(),
            "reddit": RedditChecker(),
            "facebook": FacebookChecker(),
        }
        
        logger.info(f"Initialized {len(checkers)} social media checkers")
        return checkers
    
    async def check_handle(self, 
                          handle: str, 
                          platforms: Optional[List[str]] = None) -> Dict[str, SocialCheckResult]:
        """
        Check handle availability across platforms
        
        Args:
            handle: The handle to check
            platforms: List of platforms to check (None = all)
        
        Returns:
            Dict mapping platform name to result
        """
        if platforms is None:
            platforms = list(self.checkers.keys())
        
        results = {}
        tasks = []
        
        # Create tasks for each platform
        for platform in platforms:
            if platform in self.checkers:
                checker = self.checkers[platform]
                task = checker.check_availability(handle)
                tasks.append((platform, task))
        
        # Execute concurrently
        for platform, task in tasks:
            try:
                result = await task
                results[platform] = result
            except Exception as e:
                logger.error(f"Error checking {platform} for {handle}: {e}")
                results[platform] = SocialCheckResult(
                    platform=platform,
                    handle=handle,
                    available=False,
                    error=str(e)
                )
        
        return results
    
    async def check_multiple_handles(self,
                                   handles: List[str],
                                   platforms: Optional[List[str]] = None,
                                   max_concurrent: int = 50) -> Dict[str, Dict[str, SocialCheckResult]]:
        """
        Check multiple handles across platforms
        
        Args:
            handles: List of handles to check
            platforms: List of platforms (None = all)
            max_concurrent: Maximum concurrent checks
        
        Returns:
            Nested dict: {handle: {platform: result}}
        """
        if platforms is None:
            platforms = list(self.checkers.keys())
        
        results = {handle: {} for handle in handles}
        
        # Create all tasks
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def check_with_semaphore(handle: str, platform: str):
            async with semaphore:
                if platform in self.checkers:
                    result = await self.checkers[platform].check_availability(handle)
                    results[handle][platform] = result
        
        # Create tasks
        tasks = []
        for handle in handles:
            for platform in platforms:
                task = check_with_semaphore(handle, platform)
                tasks.append(task)
        
        # Execute with progress
        total = len(tasks)
        
        with PerformanceTimer(f"Checking {len(handles)} handles on {len(platforms)} platforms"):
            for i in range(0, len(tasks), 100):
                batch = tasks[i:i + 100]
                await asyncio.gather(*batch)
                logger.info(f"Social check progress: {min(i + 100, total)}/{total}")
        
        return results
    
    def get_platform_requirements(self) -> Dict[str, Dict[str, any]]:
        """Get platform-specific requirements"""
        return {
            "twitter": {
                "min_length": 1,
                "max_length": 15,
                "allowed_chars": "alphanumeric + underscore",
                "case_sensitive": False
            },
            "instagram": {
                "min_length": 1,
                "max_length": 30,
                "allowed_chars": "alphanumeric + underscore + period",
                "case_sensitive": False
            },
            "tiktok": {
                "min_length": 2,
                "max_length": 24,
                "allowed_chars": "alphanumeric + underscore + period",
                "case_sensitive": False
            },
            "youtube": {
                "min_length": 3,
                "max_length": 30,
                "allowed_chars": "alphanumeric + underscore + hyphen + period",
                "case_sensitive": False
            },
            "github": {
                "min_length": 1,
                "max_length": 39,
                "allowed_chars": "alphanumeric + hyphen (not at start/end)",
                "case_sensitive": True
            },
            "linkedin": {
                "min_length": 3,
                "max_length": 100,
                "allowed_chars": "alphanumeric + hyphen",
                "case_sensitive": False
            },
            "reddit": {
                "min_length": 3,
                "max_length": 20,
                "allowed_chars": "alphanumeric + underscore + hyphen",
                "case_sensitive": True
            },
            "facebook": {
                "min_length": 5,
                "max_length": 50,
                "allowed_chars": "alphanumeric + period",
                "case_sensitive": False
            }
        }
    
    def suggest_platform_specific_handles(self, base_handle: str) -> Dict[str, List[str]]:
        """Suggest platform-specific variations of a handle"""
        suggestions = {}
        requirements = self.get_platform_requirements()
        
        for platform, reqs in requirements.items():
            platform_suggestions = []
            
            # Clean base handle for platform
            clean_handle = self.checkers[platform].sanitize_handle(base_handle)
            
            # Check length
            if len(clean_handle) < reqs["min_length"]:
                # Add suffix
                for suffix in ["hq", "app", "official", "real"]:
                    suggestion = f"{clean_handle}{suffix}"
                    if len(suggestion) <= reqs["max_length"]:
                        platform_suggestions.append(suggestion)
            
            elif len(clean_handle) > reqs["max_length"]:
                # Truncate
                platform_suggestions.append(clean_handle[:reqs["max_length"]])
            
            else:
                platform_suggestions.append(clean_handle)
            
            # Add variations
            if len(clean_handle) <= reqs["max_length"] - 3:
                platform_suggestions.extend([
                    f"{clean_handle}hq",
                    f"{clean_handle}app",
                    f"the{clean_handle}",
                    f"{clean_handle}co"
                ])
            
            # Filter by length
            suggestions[platform] = [
                s for s in platform_suggestions 
                if reqs["min_length"] <= len(s) <= reqs["max_length"]
            ][:5]
        
        return suggestions