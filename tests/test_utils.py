"""Tests for utility functions and classes"""

import asyncio
import json
import time
from unittest.mock import Mock, patch

import pytest

from src.utils import (
    RateLimiter,
    NetworkClient,
    AsyncNetworkClient,
    cache_key,
    cached,
    batch_process,
    async_batch_process,
    sanitize_domain_name,
    is_valid_domain,
    get_domain_parts,
    PerformanceTimer,
)


class TestRateLimiter:
    """Test rate limiting functionality"""
    
    def test_rate_limiter_basic(self):
        """Test basic rate limiting"""
        limiter = RateLimiter(calls_per_second=2)
        
        start_time = time.time()
        for _ in range(3):
            limiter.wait_if_needed()
        end_time = time.time()
        
        # Should take at least 1 second for 3 calls at 2/second
        assert end_time - start_time >= 0.5
    
    def test_rate_limiter_cleanup(self):
        """Test that old calls are cleaned up"""
        limiter = RateLimiter(calls_per_second=10)
        
        # Add some calls
        limiter.call_times = [time.time() - 2, time.time() - 1.5, time.time() - 0.5]
        limiter.wait_if_needed()
        
        # Old calls should be removed
        assert len(limiter.call_times) <= 2


class TestNetworkClient:
    """Test NetworkClient functionality"""
    
    @patch('requests.Session')
    def test_network_client_initialization(self, mock_session):
        """Test NetworkClient initialization"""
        client = NetworkClient(rate_limit=100)
        
        assert client.rate_limiter.calls_per_second == 100
        assert client.timeout == 10
        assert client.max_retries == 3
    
    @patch('requests.Session.get')
    def test_get_request_success(self, mock_get):
        """Test successful GET request"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        client = NetworkClient()
        response = client.get("https://example.com")
        
        assert response == mock_response
        mock_get.assert_called_once()
    
    @patch('requests.Session.post')
    def test_post_request_success(self, mock_post):
        """Test successful POST request"""
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        client = NetworkClient()
        response = client.post("https://example.com", json={"test": "data"})
        
        assert response == mock_response
        mock_post.assert_called_once()
    
    @patch('requests.Session.head')
    def test_head_request_failure(self, mock_head):
        """Test HEAD request failure handling"""
        mock_head.side_effect = Exception("Network error")
        
        client = NetworkClient()
        response = client.head("https://example.com")
        
        assert response is None


class TestAsyncNetworkClient:
    """Test AsyncNetworkClient functionality"""
    
    @pytest.mark.asyncio
    async def test_async_client_context_manager(self):
        """Test async client as context manager"""
        async with AsyncNetworkClient() as client:
            assert client.session is not None
        
        # Session should be closed after exiting context
        assert client.session.closed
    
    @pytest.mark.asyncio
    async def test_async_get_request(self):
        """Test async GET request"""
        async with AsyncNetworkClient() as client:
            # Mock the session.get method
            mock_response = Mock()
            mock_response.status = 200
            mock_response.json = Mock(return_value={"test": "data"})
            
            with patch.object(client.session, 'get') as mock_get:
                mock_get.return_value.__aenter__.return_value = mock_response
                
                result = await client.get("https://example.com")
                assert result == {"test": "data"}


class TestCaching:
    """Test caching functionality"""
    
    def test_cache_key_generation(self):
        """Test cache key generation"""
        key1 = cache_key("test", "arg1", "arg2", kwarg1="value1")
        key2 = cache_key("test", "arg1", "arg2", kwarg1="value1")
        key3 = cache_key("test", "arg1", "arg2", kwarg1="value2")
        
        # Same arguments should generate same key
        assert key1 == key2
        
        # Different arguments should generate different key
        assert key1 != key3
        
        # Key should start with prefix
        assert key1.startswith("test:")
    
    def test_cached_decorator(self):
        """Test cached decorator"""
        call_count = 0
        
        @cached("test", ttl=1)
        def expensive_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        # First call should execute function
        result1 = expensive_function(5)
        assert result1 == 10
        assert call_count == 1
        
        # Second call should use cache
        result2 = expensive_function(5)
        assert result2 == 10
        assert call_count == 1
        
        # Different argument should execute function
        result3 = expensive_function(10)
        assert result3 == 20
        assert call_count == 2
        
        # Wait for cache to expire
        time.sleep(1.1)
        result4 = expensive_function(5)
        assert result4 == 10
        assert call_count == 3


class TestBatchProcessing:
    """Test batch processing functionality"""
    
    def test_batch_process(self):
        """Test synchronous batch processing"""
        items = list(range(10))
        
        def process_item(x):
            return x * 2
        
        results = batch_process(items, process_item, batch_size=3, max_workers=2)
        
        assert len(results) == 10
        assert results == [x * 2 for x in items]
    
    def test_batch_process_with_errors(self):
        """Test batch processing with errors"""
        items = list(range(5))
        
        def process_item(x):
            if x == 2:
                raise ValueError("Test error")
            return x * 2
        
        results = batch_process(items, process_item, batch_size=2, max_workers=2)
        
        assert len(results) == 5
        assert results[2] is None  # Error item should be None
        assert results[0] == 0
        assert results[1] == 2
    
    @pytest.mark.asyncio
    async def test_async_batch_process(self):
        """Test asynchronous batch processing"""
        items = list(range(10))
        
        async def process_item(x):
            await asyncio.sleep(0.01)  # Simulate async work
            return x * 2
        
        results = await async_batch_process(items, process_item, batch_size=3, max_concurrent=2)
        
        assert len(results) == 10
        assert results == [x * 2 for x in items]


class TestDomainUtilities:
    """Test domain-related utilities"""
    
    def test_sanitize_domain_name(self):
        """Test domain name sanitization"""
        # Basic sanitization
        assert sanitize_domain_name("Test-Domain") == "test-domain"
        assert sanitize_domain_name("test_domain") == "testdomain"
        assert sanitize_domain_name("test.domain") == "testdomain"
        
        # Remove special characters
        assert sanitize_domain_name("test@domain!") == "testdomain"
        assert sanitize_domain_name("test domain") == "testdomain"
        
        # Handle leading/trailing hyphens
        assert sanitize_domain_name("-test-domain-") == "test-domain"
        
        # Handle starting with number
        assert sanitize_domain_name("123domain") == "a123domain"
        
        # Length limit
        long_name = "a" * 100
        assert len(sanitize_domain_name(long_name)) <= 63
    
    def test_is_valid_domain(self):
        """Test domain validation"""
        # Valid domains
        assert is_valid_domain("example.com")
        assert is_valid_domain("sub.example.com")
        assert is_valid_domain("test-domain.io")
        assert is_valid_domain("123.example.com")
        
        # Invalid domains
        assert not is_valid_domain("example..com")
        assert not is_valid_domain(".example.com")
        assert not is_valid_domain("example.com.")
        assert not is_valid_domain("example-.com")
        assert not is_valid_domain("-example.com")
        assert not is_valid_domain("example com")
        assert not is_valid_domain("example@.com")
        
        # Length checks
        assert not is_valid_domain("a" * 64 + ".com")  # Label too long
        assert not is_valid_domain("a." * 127 + "com")  # Domain too long
    
    def test_get_domain_parts(self):
        """Test domain parts extraction"""
        # Simple domain
        parts = get_domain_parts("example.com")
        assert parts["domain"] == "example"
        assert parts["suffix"] == "com"
        assert parts["subdomain"] == ""
        
        # Subdomain
        parts = get_domain_parts("blog.example.com")
        assert parts["domain"] == "example"
        assert parts["suffix"] == "com"
        assert parts["subdomain"] == "blog"
        
        # Multi-level TLD
        parts = get_domain_parts("example.co.uk")
        assert parts["domain"] == "example"
        assert parts["suffix"] == "co.uk"


class TestPerformanceTimer:
    """Test performance timing"""
    
    def test_performance_timer(self):
        """Test performance timer context manager"""
        with PerformanceTimer("test operation") as timer:
            time.sleep(0.1)
            # Check elapsed during operation
            assert timer.elapsed >= 0.1
        
        # Check elapsed after operation
        assert timer.elapsed >= 0.1
        assert timer.elapsed < 0.2
    
    def test_performance_timer_no_enter(self):
        """Test timer without entering context"""
        timer = PerformanceTimer("test")
        assert timer.elapsed == 0