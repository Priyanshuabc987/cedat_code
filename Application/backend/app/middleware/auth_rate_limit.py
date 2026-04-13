"""Rate limiting middleware specifically for authentication endpoints."""
from fastapi import Request, HTTPException, status
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Create rate limiter for auth endpoints
auth_limiter = Limiter(key_func=get_remote_address)

# Rate limit: 5 requests per minute for auth endpoints
AUTH_RATE_LIMIT = "5/minute"

async def check_auth_rate_limit(request: Request):
    """Check rate limit for authentication endpoints."""
    if request.url.path in ["/api/auth/login", "/api/auth/register"]:
        try:
            # Check rate limit
            auth_limiter.check_rate_limit(request, AUTH_RATE_LIMIT)
        except RateLimitExceeded:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later."
            )

