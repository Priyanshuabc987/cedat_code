"""Rate limiting middleware for authentication endpoints."""
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, HTTPException, status

# Create rate limiter
limiter = Limiter(key_func=get_remote_address)

# Rate limit decorator for auth endpoints
def rate_limit_auth():
    """Rate limit decorator for authentication endpoints (5 requests per minute)."""
    return limiter.limit("5/minute")

