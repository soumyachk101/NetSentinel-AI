import time
import logging
from fastapi import Request

logger = logging.getLogger(__name__)

_rate_limit_store: dict = {}


def _get_client_ip(request: Request) -> str:
    """Extract client IP, handling proxy headers if configured."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _check_rate_limit(key: str, limit: int = 60, window: int = 60) -> tuple:
    """Check rate limit. Returns (allowed, remaining, retry_after)."""
    now = time.time()
    if key not in _rate_limit_store:
        _rate_limit_store[key] = []

    # Clean old entries
    _rate_limit_store[key] = [t for t in _rate_limit_store[key] if now - t < window]

    if len(_rate_limit_store[key]) >= limit:
        retry_after = int(window - (now - _rate_limit_store[key][0]))
        return False, 0, retry_after

    _rate_limit_store[key].append(now)
    return True, limit - len(_rate_limit_store[key]), 0


async def rate_limit_middleware(request: Request, call_next):
    """Rate limiting middleware."""
    key = _get_client_ip(request)
    allowed, remaining, retry_after = _check_rate_limit(key)

    if not allowed:
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=429,
            content={"detail": f"Rate limit exceeded. Retry after {retry_after}s"},
            headers={"Retry-After": str(retry_after)},
        )

    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(remaining)
    return response
