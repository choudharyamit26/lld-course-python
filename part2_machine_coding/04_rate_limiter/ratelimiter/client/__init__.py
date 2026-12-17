"""
Rate limiter CLIENT library: fast local decisions, pluggable algorithms.
Keep the same package structure as the server ("We emphasize the importance
of maintaining a consistent package structure throughout the project").
"""
from .api import RateLimiterClient

__all__ = ["RateLimiterClient"]
