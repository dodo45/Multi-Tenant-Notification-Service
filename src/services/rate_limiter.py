"""Simple per-tenant rate limiter using sliding window (in-memory)."""
from collections import defaultdict
from time import time
from typing import Optional

from cachetools import TTLCache


class RateLimiter:
    """In-memory rate limiter. Use Redis for distributed deployments."""

    def __init__(self, requests: int = 100, window_seconds: int = 60):
        self.requests = requests
        self.window_seconds = window_seconds
        # tenant_id -> list of timestamps (we keep last N for sliding window)
        self._counts: dict[str, list[float]] = defaultdict(list)
        # Optional: TTLCache to limit memory for inactive tenants
        self._cache = TTLCache(maxsize=10000, ttl=window_seconds * 2)

    def _trim_old(self, tenant_id: str, now: float) -> None:
        """Remove timestamps outside the window."""
        cutoff = now - self.window_seconds
        self._counts[tenant_id] = [t for t in self._counts[tenant_id] if t > cutoff]

    def is_allowed(
        self, tenant_id: str, limit_override: Optional[int] = None
    ) -> tuple[bool, Optional[int]]:
        """
        Check if request is allowed. Returns (allowed, retry_after_seconds).
        retry_after_seconds is None if allowed, else seconds until window resets.
        limit_override: per-tenant rate limit (overrides default).
        """
        limit = limit_override if limit_override is not None else self.requests
        now = time()
        self._trim_old(tenant_id, now)
        timestamps = self._counts[tenant_id]
        if len(timestamps) < limit:
            timestamps.append(now)
            return True, None
        # Rate limited - retry after oldest request expires
        oldest = min(timestamps)
        retry_after = int(self.window_seconds - (now - oldest) + 0.5)
        return False, max(1, retry_after)

    def get_remaining(self, tenant_id: str) -> int:
        """Get remaining requests in current window."""
        now = time()
        self._trim_old(tenant_id, now)
        return max(0, self.requests - len(self._counts[tenant_id]))


# Global instance - configure from settings in main
_limiter: Optional[RateLimiter] = None


def get_rate_limiter(requests: int = 100, window_seconds: int = 60) -> RateLimiter:
    """Get or create rate limiter."""
    global _limiter
    if _limiter is None:
        _limiter = RateLimiter(requests=requests, window_seconds=window_seconds)
    return _limiter
