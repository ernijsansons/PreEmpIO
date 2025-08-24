"""Rate limiting middleware for FastAPI"""

import time
import asyncio
from typing import Dict, Optional, Callable, Any
from collections import defaultdict
from datetime import datetime, timedelta

import redis
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from loguru import logger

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


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware for FastAPI using token bucket algorithm"""
    
    def __init__(self, 
                 app,
                 redis_client: Optional[redis.Redis] = None,
                 default_capacity: int = 100,
                 default_refill_rate: float = 10):
        super().__init__(app)
        self.redis_client = redis_client
        self.default_capacity = default_capacity
        self.default_refill_rate = default_refill_rate
        
        # In-memory buckets for fallback
        self.local_buckets: Dict[str, TokenBucket] = defaultdict(
            lambda: TokenBucket(default_capacity, default_refill_rate)
        )
        
        # Endpoint-specific limits
        self.endpoint_limits = {
            "/api/domains/check": (50, 5),              # 50 requests, 5/sec refill
            "/api/domains/bulk-check": (10, 1),         # 10 requests, 1/sec refill
            "/api/trends/analyze": (20, 2),             # 20 requests, 2/sec refill
            "/api/generate/names": (30, 3),             # 30 requests, 3/sec refill
            "/api/dashboard/stats": (100, 10),          # 100 requests, 10/sec refill
            "/api/dashboard/crystal-ball": (50, 5),     # 50 requests, 5/sec refill
            "/api/dashboard/viral-cascade": (50, 5),    # 50 requests, 5/sec refill
            "/api/dashboard/vc-intelligence": (50, 5),  # 50 requests, 5/sec refill
        }
        
        # Skip rate limiting for these paths
        self.skip_paths = {"/", "/health", "/metrics", "/docs", "/redoc", "/openapi.json"}
    
    def _get_identifier(self, request: Request) -> str:
        """Extract client identifier from request"""
        # Check for API key first
        api_key = request.headers.get("X-API-Key")
        if api_key:
            return f"api_key:{api_key}"
        
        # Fall back to IP address
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Get the first IP in the chain
            return forwarded_for.split(",")[0].strip()
        
        return request.client.host if request.client else "unknown"
    
    def _get_endpoint_limits(self, path: str) -> tuple[int, float]:
        """Get rate limits for specific endpoint"""
        # Match exact path first
        if path in self.endpoint_limits:
            return self.endpoint_limits[path]
        
        # Match path prefix
        for endpoint, limits in self.endpoint_limits.items():
            if path.startswith(endpoint):
                return limits
        
        # Default limits
        return self.default_capacity, self.default_refill_rate
    
    async def check_limit(self, 
                         identifier: str, 
                         endpoint: str, 
                         tokens: int = 1) -> tuple[bool, Optional[float]]:
        """Check if request is within rate limit"""
        capacity, refill_rate = self._get_endpoint_limits(endpoint)
        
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
        key = f"rate_limit:{endpoint}:{identifier}"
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
                             allowed: bool,
                             retry_after: Optional[float] = None) -> Dict[str, str]:
        """Generate rate limit headers for response"""
        capacity, _ = self._get_endpoint_limits(endpoint)
        
        headers = {
            "X-RateLimit-Limit": str(capacity),
            "X-RateLimit-Reset": str(int(time.time() + 3600)),  # Reset in 1 hour
        }
        
        if not allowed and retry_after:
            headers["Retry-After"] = str(int(retry_after))
            headers["X-RateLimit-Remaining"] = "0"
        
        return headers
    
    async def dispatch(self, request: Request, call_next):
        """Process the request with rate limiting"""
        # Skip rate limiting for certain paths
        if request.url.path in self.skip_paths:
            return await call_next(request)
        
        # Get client identifier
        identifier = self._get_identifier(request)
        
        # Check rate limit
        allowed, retry_after = await self.check_limit(
            identifier, request.url.path
        )
        
        if not allowed:
            # Rate limit exceeded
            headers = self.get_rate_limit_headers(
                request.url.path, allowed, retry_after
            )
            
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded",
                    "retry_after": retry_after,
                    "message": f"Please retry after {int(retry_after)} seconds"
                },
                headers=headers
            )
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        headers = self.get_rate_limit_headers(request.url.path, allowed)
        for key, value in headers.items():
            response.headers[key] = value
        
        return response


def create_rate_limiter(app, redis_url: Optional[str] = None):
    """Create and configure rate limiter for FastAPI app"""
    redis_client = None
    
    if redis_url:
        try:
            redis_client = redis.from_url(redis_url)
            logger.info("Connected to Redis for rate limiting")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}. Using in-memory rate limiting.")
    
    # Add middleware
    app.add_middleware(
        RateLimitMiddleware,
        redis_client=redis_client,
        default_capacity=settings.rate_limit_per_second * 60,  # Per minute
        default_refill_rate=settings.rate_limit_per_second
    )
    
    logger.info("Rate limiting middleware configured")