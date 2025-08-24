"""Rate limiting middleware for API endpoints"""

import time
import asyncio
from functools import wraps
from typing import Dict, Optional, Callable, Any
from collections import defaultdict
from datetime import datetime, timedelta

import redis
from loguru import logger
from aiohttp import web

from ...config import settings


class TokenBucket:
    """Token bucket algorithm for rate limiting"""
    
    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.tokens = capacity
        self.refill_rate = refill_rate
        self.last_refill = time.time()
    
    def consume(self, tokens: int = 1) -> bool:
        """Try to consume tokens from the bucket"""
        current_time = time.time()
        elapsed = current_time - self.last_refill
        
        # Refill tokens based on elapsed time
        tokens_to_add = elapsed * self.refill_rate
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill = current_time
        
        # Try to consume tokens
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False
    
    def time_until_refill(self, tokens: int = 1) -> float:
        """Calculate time until enough tokens are available"""
        if self.tokens >= tokens:
            return 0
        
        tokens_needed = tokens - self.tokens
        return tokens_needed / self.refill_rate


class RateLimiter:
    """Rate limiter using token bucket algorithm with Redis backend"""
    
    def __init__(self, 
                 redis_client: Optional[redis.Redis] = None,
                 default_capacity: int = 100,
                 default_refill_rate: float = 10):
        """
        Initialize rate limiter
        
        Args:
            redis_client: Redis client for distributed rate limiting
            default_capacity: Default bucket capacity
            default_refill_rate: Default tokens per second
        """
        self.redis_client = redis_client
        self.default_capacity = default_capacity
        self.default_refill_rate = default_refill_rate
        
        # In-memory buckets for fallback
        self.local_buckets: Dict[str, TokenBucket] = defaultdict(
            lambda: TokenBucket(default_capacity, default_refill_rate)
        )
        
        # Endpoint-specific limits
        self.endpoint_limits = {
            "/api/domains/check": (50, 5),      # 50 requests, 5/sec refill
            "/api/domains/bulk-check": (10, 1),  # 10 requests, 1/sec refill
            "/api/trends/analyze": (20, 2),      # 20 requests, 2/sec refill
            "/api/generate/names": (30, 3),      # 30 requests, 3/sec refill
            "/api/ai/score": (100, 10),         # 100 requests, 10/sec refill
        }
    
    def _get_bucket_key(self, identifier: str, endpoint: str) -> str:
        """Generate Redis key for rate limit bucket"""
        return f"rate_limit:{endpoint}:{identifier}"
    
    async def check_limit(self, 
                         identifier: str, 
                         endpoint: str, 
                         tokens: int = 1) -> tuple[bool, Optional[float]]:
        """
        Check if request is within rate limit
        
        Args:
            identifier: Client identifier (IP, API key, etc.)
            endpoint: API endpoint being accessed
            tokens: Number of tokens to consume
            
        Returns:
            Tuple of (allowed, retry_after_seconds)
        """
        # Get endpoint-specific limits or use defaults
        capacity, refill_rate = self.endpoint_limits.get(
            endpoint, 
            (self.default_capacity, self.default_refill_rate)
        )
        
        if self.redis_client:
            try:
                return await self._check_redis_limit(
                    identifier, endpoint, tokens, capacity, refill_rate
                )
            except Exception as e:
                logger.error(f"Redis rate limit error: {e}")
                # Fall back to local limiting
        
        # Use local in-memory limiting
        bucket_key = f"{endpoint}:{identifier}"
        bucket = self.local_buckets[bucket_key]
        
        # Update bucket parameters if different
        if bucket.capacity != capacity or bucket.refill_rate != refill_rate:
            bucket.capacity = capacity
            bucket.refill_rate = refill_rate
        
        if bucket.consume(tokens):
            return True, None
        else:
            retry_after = bucket.time_until_refill(tokens)
            return False, retry_after
    
    async def _check_redis_limit(self, 
                               identifier: str,
                               endpoint: str,
                               tokens: int,
                               capacity: int,
                               refill_rate: float) -> tuple[bool, Optional[float]]:
        """Check rate limit using Redis backend"""
        key = self._get_bucket_key(identifier, endpoint)
        current_time = time.time()
        
        # Lua script for atomic token bucket operations
        lua_script = """
        local key = KEYS[1]
        local capacity = tonumber(ARGV[1])
        local refill_rate = tonumber(ARGV[2])
        local tokens_requested = tonumber(ARGV[3])
        local current_time = tonumber(ARGV[4])
        
        local bucket = redis.call('HMGET', key, 'tokens', 'last_refill')
        local tokens = tonumber(bucket[1]) or capacity
        local last_refill = tonumber(bucket[2]) or current_time
        
        -- Calculate refill
        local elapsed = current_time - last_refill
        local tokens_to_add = elapsed * refill_rate
        tokens = math.min(capacity, tokens + tokens_to_add)
        
        -- Try to consume tokens
        if tokens >= tokens_requested then
            tokens = tokens - tokens_requested
            redis.call('HMSET', key, 'tokens', tokens, 'last_refill', current_time)
            redis.call('EXPIRE', key, 3600)  -- Expire after 1 hour
            return {1, 0}
        else
            -- Calculate retry after
            local tokens_needed = tokens_requested - tokens
            local retry_after = tokens_needed / refill_rate
            redis.call('HMSET', key, 'tokens', tokens, 'last_refill', current_time)
            redis.call('EXPIRE', key, 3600)
            return {0, retry_after}
        end
        """
        
        result = await asyncio.to_thread(
            self.redis_client.eval,
            lua_script,
            1,
            key,
            capacity,
            refill_rate,
            tokens,
            current_time
        )
        
        allowed = bool(result[0])
        retry_after = result[1] if not allowed else None
        
        return allowed, retry_after
    
    def get_rate_limit_headers(self, 
                             endpoint: str,
                             identifier: str,
                             allowed: bool,
                             retry_after: Optional[float] = None) -> Dict[str, str]:
        """Generate rate limit headers for response"""
        capacity, refill_rate = self.endpoint_limits.get(
            endpoint,
            (self.default_capacity, self.default_refill_rate)
        )
        
        headers = {
            "X-RateLimit-Limit": str(capacity),
            "X-RateLimit-Reset": str(int(time.time() + 3600)),  # Reset in 1 hour
        }
        
        if not allowed and retry_after:
            headers["Retry-After"] = str(int(retry_after))
            headers["X-RateLimit-Remaining"] = "0"
        
        return headers


def rate_limit_decorator(endpoint: Optional[str] = None,
                        get_identifier: Optional[Callable] = None):
    """
    Decorator for rate limiting async functions
    
    Args:
        endpoint: Override endpoint name
        get_identifier: Function to extract identifier from request
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(request: web.Request, *args, **kwargs):
            # Get rate limiter from app
            rate_limiter = request.app.get('rate_limiter')
            if not rate_limiter:
                # No rate limiter configured, allow request
                return await func(request, *args, **kwargs)
            
            # Get identifier
            if get_identifier:
                identifier = get_identifier(request)
            else:
                # Default to IP address
                identifier = request.remote or request.headers.get('X-Forwarded-For', 'unknown')
            
            # Get endpoint
            endpoint_name = endpoint or request.path
            
            # Check rate limit
            allowed, retry_after = await rate_limiter.check_limit(
                identifier, endpoint_name
            )
            
            if not allowed:
                # Rate limit exceeded
                headers = rate_limiter.get_rate_limit_headers(
                    endpoint_name, identifier, allowed, retry_after
                )
                
                return web.json_response(
                    {
                        "error": "Rate limit exceeded",
                        "retry_after": retry_after,
                        "message": f"Please retry after {int(retry_after)} seconds"
                    },
                    status=429,
                    headers=headers
                )
            
            # Add rate limit headers to response
            response = await func(request, *args, **kwargs)
            
            if isinstance(response, web.Response):
                headers = rate_limiter.get_rate_limit_headers(
                    endpoint_name, identifier, allowed
                )
                for key, value in headers.items():
                    response.headers[key] = value
            
            return response
        
        return wrapper
    return decorator


# Middleware factory for aiohttp
@web.middleware
async def rate_limit_middleware(request: web.Request, handler):
    """Rate limiting middleware for all requests"""
    rate_limiter = request.app.get('rate_limiter')
    
    if not rate_limiter:
        # No rate limiter configured
        return await handler(request)
    
    # Skip rate limiting for certain paths
    skip_paths = ['/health', '/metrics', '/']
    if request.path in skip_paths:
        return await handler(request)
    
    # Get identifier (IP address or API key)
    identifier = request.remote or request.headers.get('X-Forwarded-For', 'unknown')
    
    # Check for API key
    api_key = request.headers.get('X-API-Key')
    if api_key:
        identifier = f"api_key:{api_key}"
    
    # Check rate limit
    allowed, retry_after = await rate_limiter.check_limit(
        identifier, request.path
    )
    
    if not allowed:
        headers = rate_limiter.get_rate_limit_headers(
            request.path, identifier, allowed, retry_after
        )
        
        return web.json_response(
            {
                "error": "Rate limit exceeded",
                "retry_after": retry_after,
                "message": f"Please retry after {int(retry_after)} seconds"
            },
            status=429,
            headers=headers
        )
    
    # Process request and add rate limit headers
    response = await handler(request)
    
    if isinstance(response, web.Response):
        headers = rate_limiter.get_rate_limit_headers(
            request.path, identifier, allowed
        )
        for key, value in headers.items():
            response.headers[key] = value
    
    return response