"""
Rate limiting algorithms - pluggable (Strategy pattern).

The algorithm must be pluggable so each service can use the kind it needs. Services also want a set
of STANDARD algorithms they don't have to code: sliding window, token
bucket, leaky bucket, timer wheel...

Every algorithm answers ONE fast, synchronous question:
    should_accept(now) -> bool
and may react to outcomes:
    on_accept(now) / on_reject(now)        (forward / back pressure)
plus sync_global(count): a heartbeat told us how many requests ALL instances
accepted in the window.

DEPENDENCY INVERSION: an algorithm needs a
ServiceConfig, and fetching it means calling the server. Making that call
inside the constructor would block whoever creates the object (or force the
constructor to juggle a Future). Instead the config is fetched FIRST (on a
separate thread pool) and INJECTED into the constructor. The algorithm
depends on the abstraction "a config", not on how to fetch one.
"""
import threading
from abc import ABC, abstractmethod
from collections import deque
from typing import Deque

from ratelimiter.common import ServiceConfig


class RateLimitingAlgorithm(ABC):
    def __init__(self, config: ServiceConfig) -> None:
        self.config = config
        self._lock = threading.Lock()

    @abstractmethod
    def should_accept(self, now: int) -> bool: ...

    def on_accept(self, now: int) -> None:
        """Forward pressure hook (default: nothing)."""

    def on_reject(self, now: int) -> None:
        """Back pressure hook (default: nothing)."""

    def sync_global(self, accepted_everywhere: int, now: int) -> None:
        """Heartbeat result hook (default: nothing)."""


class SlidingWindow(RateLimitingAlgorithm):
    """
    Keep the timestamps of accepted requests from the last time unit.

        should_accept(now):
            drop timestamps older than now - time_unit     ("clearing stale entries")
            if len(timestamps) < threshold: record now, accept
            else: reject

    A deque gives O(1) append and O(1) removal of the oldest entries.

    BACK PRESSURE: when the
    caller reports that an accepted request then FAILED downstream
    (on_reject), shrink the window threshold by 1 - push the pressure back to the caller. FORWARD PRESSURE on success
    grows it back - but this series catches its own bug: threshold += 1 on
    every accept lets the threshold grow without bound.
    So growth is fractional (+0.5) and CAPPED at the configured limit.
    """

    def __init__(self, config: ServiceConfig, back_pressure: bool = True,
                 forward_step: float = 0.5, min_threshold: int = 1) -> None:
        super().__init__(config)
        self.timestamps: Deque[int] = deque()
        self.threshold: float = config.limit
        self.back_pressure = back_pressure
        self.forward_step = forward_step
        self.min_threshold = min_threshold
        self._global_extra = 0          # accepted by OTHER instances (from heartbeats)

    def _clear_stale(self, now: int) -> None:
        window_start = now - self.config.time_unit.millis
        while self.timestamps and self.timestamps[0] <= window_start:
            self.timestamps.popleft()

    def should_accept(self, now: int) -> bool:
        with self._lock:
            self._clear_stale(now)
            if len(self.timestamps) + self._global_extra < int(self.threshold):
                self.timestamps.append(now)
                return True
            return False

    def on_accept(self, now: int) -> None:
        if self.back_pressure:
            with self._lock:
                self.threshold = min(self.config.limit, self.threshold + self.forward_step)

    def on_reject(self, now: int) -> None:
        if self.back_pressure:
            with self._lock:
                self.threshold = max(self.min_threshold, self.threshold - 1)

    def sync_global(self, accepted_everywhere: int, now: int) -> None:
        with self._lock:
            self._clear_stale(now)
            self._global_extra = max(0, accepted_everywhere - len(self.timestamps))


class TokenBucket(RateLimitingAlgorithm):
    """
    A second standard algorithm, to show plug-and-play. Tokens refill at
    limit / time_unit; each request takes one; bursts up to `limit` allowed.
    """

    def __init__(self, config: ServiceConfig) -> None:
        super().__init__(config)
        self.tokens = float(config.limit)
        self.last_refill = None

    def should_accept(self, now: int) -> bool:
        with self._lock:
            if self.last_refill is None:
                self.last_refill = now
            rate = self.config.limit / self.config.time_unit.millis
            self.tokens = min(self.config.limit, self.tokens + (now - self.last_refill) * rate)
            self.last_refill = now
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            return False


__all__ = ["RateLimitingAlgorithm", "SlidingWindow", "TokenBucket"]
