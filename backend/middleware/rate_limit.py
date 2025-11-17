"""
Rate limiting middleware for API endpoints.
"""
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, Tuple
import time


class RateLimiter:
    """Simple in-memory rate limiter."""
    
    def __init__(self, requests_per_minute: int = 60, requests_per_hour: int = 1000):
        """
        Initialize rate limiter.
        
        Args:
            requests_per_minute: Maximum requests per minute per IP
            requests_per_hour: Maximum requests per hour per IP
        """
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.minute_requests: Dict[str, list] = defaultdict(list)
        self.hour_requests: Dict[str, list] = defaultdict(list)
        self._cleanup_interval = 300  # Clean up every 5 minutes
        self._last_cleanup = time.time()
    
    def _cleanup_old_entries(self):
        """Remove old entries to prevent memory leaks."""
        current_time = time.time()
        if current_time - self._last_cleanup < self._cleanup_interval:
            return
        
        cutoff_minute = current_time - 60
        cutoff_hour = current_time - 3600
        
        for ip in list(self.minute_requests.keys()):
            self.minute_requests[ip] = [
                t for t in self.minute_requests[ip] if t > cutoff_minute
            ]
            if not self.minute_requests[ip]:
                del self.minute_requests[ip]
        
        for ip in list(self.hour_requests.keys()):
            self.hour_requests[ip] = [
                t for t in self.hour_requests[ip] if t > cutoff_hour
            ]
            if not self.hour_requests[ip]:
                del self.hour_requests[ip]
        
        self._last_cleanup = current_time
    
    def is_allowed(self, client_ip: str) -> Tuple[bool, str]:
        """
        Check if request is allowed.
        
        Args:
            client_ip: Client IP address
            
        Returns:
            Tuple of (is_allowed, message)
        """
        self._cleanup_old_entries()
        current_time = time.time()
        
        # Check minute limit
        minute_window = current_time - 60
        self.minute_requests[client_ip] = [
            t for t in self.minute_requests[client_ip] if t > minute_window
        ]
        
        if len(self.minute_requests[client_ip]) >= self.requests_per_minute:
            return False, "Rate limit exceeded: too many requests per minute"
        
        # Check hour limit
        hour_window = current_time - 3600
        self.hour_requests[client_ip] = [
            t for t in self.hour_requests[client_ip] if t > hour_window
        ]
        
        if len(self.hour_requests[client_ip]) >= self.requests_per_hour:
            return False, "Rate limit exceeded: too many requests per hour"
        
        # Record request
        self.minute_requests[client_ip].append(current_time)
        self.hour_requests[client_ip].append(current_time)
        
        return True, "OK"


# Global rate limiter instance
rate_limiter = RateLimiter(requests_per_minute=60, requests_per_hour=1000)


async def rate_limit_middleware(request: Request, call_next):
    """
    Rate limiting middleware.
    
    Args:
        request: FastAPI request
        call_next: Next middleware/route handler
        
    Returns:
        Response
    """
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Check rate limit
    is_allowed, message = rate_limiter.is_allowed(client_ip)
    
    if not is_allowed:
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={
                "detail": message,
                "retry_after": 60
            },
            headers={
                "Retry-After": "60",
                "X-RateLimit-Limit": "60",
                "X-RateLimit-Remaining": "0"
            }
        )
    
    response = await call_next(request)
    
    # Add rate limit headers
    remaining_minute = rate_limiter.requests_per_minute - len(
        [t for t in rate_limiter.minute_requests[client_ip] if t > time.time() - 60]
    )
    remaining_hour = rate_limiter.requests_per_hour - len(
        [t for t in rate_limiter.hour_requests[client_ip] if t > time.time() - 3600]
    )
    
    response.headers["X-RateLimit-Limit"] = str(rate_limiter.requests_per_minute)
    response.headers["X-RateLimit-Remaining"] = str(max(0, remaining_minute))
    response.headers["X-RateLimit-Reset"] = str(int(time.time()) + 60)
    
    return response

