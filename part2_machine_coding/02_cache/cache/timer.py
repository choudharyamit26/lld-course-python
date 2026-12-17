"""
Timer - injected clock.

Do not read the system clock; pass the time in. Production uses Timer (real milliseconds); tests use SettableTimer
to jump forward in time and check expiry deterministically.
"""
import threading
import time


class Timer:
    def now(self) -> int:
        return int(time.time() * 1000)


class SettableTimer(Timer):
    def __init__(self, start: int = 0) -> None:
        self._now = start
        self._lock = threading.Lock()

    def now(self) -> int:
        with self._lock:
            return self._now

    def advance(self, ms: int) -> None:
        with self._lock:
            self._now += ms
