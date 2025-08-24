"""Retry logic with exponential backoff and circuit breaker"""

import asyncio
import time
from functools import wraps
from typing import Optional, Callable, Dict, Any, Type, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum

from loguru import logger
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_retry,
    after_retry,
    RetryError
)


class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"      # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if service recovered


class CircuitBreaker:
    """Circuit breaker pattern implementation"""
    
    def __init__(self,
                 failure_threshold: int = 5,
                 recovery_timeout: int = 60,
                 expected_exception: Type[Exception] = Exception):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.state = CircuitState.CLOSED
    
    def call(self, func: Callable) -> Any:
        """Execute function with circuit breaker protection"""
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
            else:
                raise Exception(f"Circuit breaker is OPEN for {func.__name__}")
        
        try:
            result = func()
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise e
    
    async def async_call(self, func: Callable) -> Any:
        """Execute async function with circuit breaker protection"""
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
            else:
                raise Exception(f"Circuit breaker is OPEN for {func.__name__}")
        
        try:
            result = await func()
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise e
    
    def _should_attempt_reset(self) -> bool:
        """Check if we should try to reset the circuit"""
        return (
            self.last_failure_time and
            datetime.now() >= self.last_failure_time + timedelta(seconds=self.recovery_timeout)
        )
    
    def _on_success(self):
        """Handle successful call"""
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            logger.warning(f"Circuit breaker opened after {self.failure_count} failures")


# Global circuit breakers for different services
circuit_breakers: Dict[str, CircuitBreaker] = {}


def get_circuit_breaker(service_name: str,
                       failure_threshold: int = 5,
                       recovery_timeout: int = 60) -> CircuitBreaker:
    """Get or create circuit breaker for a service"""
    if service_name not in circuit_breakers:
        circuit_breakers[service_name] = CircuitBreaker(
            failure_threshold=failure_threshold,
            recovery_timeout=recovery_timeout
        )
    return circuit_breakers[service_name]


def log_retry_attempt(retry_state):
    """Log retry attempts"""
    logger.warning(
        f"Retrying {retry_state.fn.__name__} "
        f"(attempt {retry_state.attempt_number})"
    )


def log_retry_success(retry_state):
    """Log successful retry"""
    logger.info(
        f"Successfully completed {retry_state.fn.__name__} "
        f"after {retry_state.attempt_number} attempts"
    )


def retry_with_backoff(
    max_attempts: int = 3,
    min_wait: int = 1,
    max_wait: int = 30,
    exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]] = Exception,
    circuit_breaker_name: Optional[str] = None
):
    """
    Retry decorator with exponential backoff
    
    Args:
        max_attempts: Maximum number of retry attempts
        min_wait: Minimum wait time between retries (seconds)
        max_wait: Maximum wait time between retries (seconds)
        exceptions: Exception types to retry on
        circuit_breaker_name: Optional circuit breaker service name
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            # Check circuit breaker if configured
            if circuit_breaker_name:
                breaker = get_circuit_breaker(circuit_breaker_name)
                return await breaker.async_call(
                    lambda: retry_async_function(func, *args, **kwargs)
                )
            else:
                return await retry_async_function(func, *args, **kwargs)
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            # Check circuit breaker if configured
            if circuit_breaker_name:
                breaker = get_circuit_breaker(circuit_breaker_name)
                return breaker.call(
                    lambda: retry_sync_function(func, *args, **kwargs)
                )
            else:
                return retry_sync_function(func, *args, **kwargs)
        
        # Tenacity retry configuration
        retry_decorator = retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(min=min_wait, max=max_wait),
            retry=retry_if_exception_type(exceptions),
            before=before_retry(log_retry_attempt),
            after=after_retry(log_retry_success),
            reraise=True
        )
        
        # Apply tenacity decorator
        retry_async_function = retry_decorator(func)
        retry_sync_function = retry_decorator(func)
        
        # Return appropriate wrapper based on function type
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


# Specific retry decorators for common operations
def retry_domain_check(func):
    """Retry decorator specifically for domain checking"""
    return retry_with_backoff(
        max_attempts=3,
        min_wait=2,
        max_wait=10,
        exceptions=(ConnectionError, TimeoutError, OSError),
        circuit_breaker_name="domain_checker"
    )(func)


def retry_api_call(func):
    """Retry decorator for external API calls"""
    return retry_with_backoff(
        max_attempts=5,
        min_wait=1,
        max_wait=30,
        exceptions=(ConnectionError, TimeoutError, OSError),
        circuit_breaker_name="external_api"
    )(func)


def retry_database_operation(func):
    """Retry decorator for database operations"""
    return retry_with_backoff(
        max_attempts=3,
        min_wait=0.5,
        max_wait=5,
        exceptions=(ConnectionError, TimeoutError),
        circuit_breaker_name="database"
    )(func)


class RetryManager:
    """Manage retry policies and statistics"""
    
    def __init__(self):
        self.retry_stats: Dict[str, Dict[str, int]] = {}
    
    def record_attempt(self, operation: str, success: bool):
        """Record retry attempt statistics"""
        if operation not in self.retry_stats:
            self.retry_stats[operation] = {
                "attempts": 0,
                "successes": 0,
                "failures": 0
            }
        
        self.retry_stats[operation]["attempts"] += 1
        if success:
            self.retry_stats[operation]["successes"] += 1
        else:
            self.retry_stats[operation]["failures"] += 1
    
    def get_stats(self) -> Dict[str, Dict[str, int]]:
        """Get retry statistics"""
        return self.retry_stats.copy()
    
    def reset_stats(self):
        """Reset retry statistics"""
        self.retry_stats.clear()


# Global retry manager
retry_manager = RetryManager()