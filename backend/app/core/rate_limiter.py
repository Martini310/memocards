"""Rate limiting placeholder.

This module provides a small interface for adding rate limiting later.
Implementations could use `slowapi` (Starlette-compatible) or a Redis-backed
rate limiter in production. Keep this as a placeholder for clarity.
"""
from typing import Callable


def rate_limit(limit: str = "100/hour") -> Callable:
    """Placeholder decorator for rate limiting a route.

    Args:
        limit: A human-readable limit string (e.g., "100/hour").

    Returns:
        A decorator that is currently a no-op, but keeps a consistent API.
    """

    def decorator(func: Callable) -> Callable:
        # No-op for now. Integrate with an actual limiter in a follow-up PR.
        return func

    return decorator
