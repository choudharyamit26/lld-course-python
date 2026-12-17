"""
Timer - injectable clock (a singleton in this series, via dependency injection).

Why timestamps alone can't ORDER events across machines: clocks on different machines drift and run
at different speeds, so an event stamped 4 on a fast machine may really have
happened before one stamped 3 on a slow machine. "Timestamps are good.
Usually they work, but they're not perfect." Fixes like vector clocks exist;
this bus instead orders by the position (Index) in which events were
accepted, and uses timestamps only to SEEK.

Within one process we guarantee strictly increasing timestamps (two fast
calls can read the same nanosecond, so we bump by one).
"""
import threading
import time

from eventbus.models import Timestamp


class Timer:
    def __init__(self) -> None:
        self._last = 0
        self._lock = threading.Lock()

    def get_time(self) -> Timestamp:
        with self._lock:
            self._last = max(self._last + 1, time.monotonic_ns())
            return Timestamp(self._last)
