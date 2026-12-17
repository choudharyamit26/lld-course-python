"""
RateLimiterClient - the library that runs INSIDE each service
.

Why a client? A rate limit decision must be FAST: if the rate-limit check eats into latency, it defeats its own purpose. So the client keeps a snapshot of the config and decides
locally. The server is the single source of truth; clients may hold
slightly dirty data for performance.

API (one class, as in this series):
  update_config(key, limit, unit)  -> Future     (admin: push config to server)
  load_config(key)                 -> Future     fetch config, build the algorithm
  should_accept(key)               -> bool       SYNCHRONOUS and cheap
  on_accept(key) / on_reject(key)  -> Future     callbacks, run on a LOW-PRIORITY
                                                  pool, never the request thread
  heartbeat()                      -> Future     batch counts to the server, get the
                                                  global count back

Heartbeat: three instances of a service each think they accepted 20/s; only
the server sees all 60. Clients ping it periodically with their batched
counts (one call per batch, not per request). If a client stops hearing back
it falls back to a standard policy (accept all or reject all) - here: keep
deciding locally with the last known config.

"Unknown key" policy: should_accept() for a key with no config ACCEPTS
(fail open). Failing closed would make the limiter a single point of failure.
"""
import itertools
import threading
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable, Dict, Optional, Type

from ratelimiter.client.algorithm import RateLimitingAlgorithm, SlidingWindow
from ratelimiter.common import ServiceConfig, TimeUnit
from ratelimiter.server import RateLimiterController
from ratelimiter.server.requests import HeartbeatRequest, ReadConfigRequest, UpdateConfigRequest

Clock = Callable[[], int]


class RateLimiterClient:
    _ids = itertools.count()

    def __init__(self, service: str, server: RateLimiterController, clock: Clock,
                 algorithm: Type[RateLimitingAlgorithm] = SlidingWindow,
                 client_id: Optional[str] = None) -> None:
        self.service = service
        self.server = server                    # in production: an RPC stub
        self.clock = clock                      # injected time
        self.algorithm_type = algorithm
        self.client_id = client_id or f"{service}-{next(self._ids)}"
        self.algorithms: Dict[str, RateLimitingAlgorithm] = {}
        self._pending: Dict[str, list] = {}     # key -> [accepted, rejected] since last beat
        self._pending_lock = threading.Lock()   # many request threads update counts
        # Separate pools: network calls to the server, and user callbacks.
        self._io_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="rl-io")
        self._callback_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="rl-low")

    # ---------------------------------------------------------- configuration
    def update_config(self, key: str, limit: int, unit: TimeUnit) -> Future:
        return self.server.update_config(UpdateConfigRequest(self.service, key=key,
                                                              limit=limit, time_unit=unit))

    def load_config(self, key: str) -> "Future[Optional[ServiceConfig]]":
        """Fetch on the IO pool, then build the algorithm WITH the config
        (dependency inversion: the algorithm never fetches anything)."""
        def fetch() -> Optional[ServiceConfig]:
            config = self.server.read_config(ReadConfigRequest(self.service, key=key)).result().config
            if config is not None:
                self.algorithms[key] = self.algorithm_type(config)
                self._pending.setdefault(key, [0, 0])
            return config
        return self._io_pool.submit(fetch)

    # -------------------------------------------------------------- decisions
    def should_accept(self, key: str) -> bool:
        algorithm = self.algorithms.get(key)
        if algorithm is None:
            return True                                     # fail open
        accepted = algorithm.should_accept(self.clock())
        with self._pending_lock:
            counts = self._pending.setdefault(key, [0, 0])
            counts[0 if accepted else 1] += 1
        return accepted

    def on_accept(self, key: str, callback: Callable[[], None] = lambda: None) -> Future:
        """The request went fine downstream. Runs user code + forward pressure
        on the low-priority pool. The CALLER owns what the callback does."""
        def run() -> None:
            callback()
            if key in self.algorithms:
                self.algorithms[key].on_accept(self.clock())
        return self._callback_pool.submit(run)

    def on_reject(self, key: str, callback: Callable[[], None] = lambda: None) -> Future:
        """The request failed/was rejected downstream -> back pressure."""
        def run() -> None:
            callback()
            if key in self.algorithms:
                self.algorithms[key].on_reject(self.clock())
        return self._callback_pool.submit(run)

    # -------------------------------------------------------------- heartbeat
    def heartbeat(self) -> Future:
        def beat() -> None:
            now = self.clock()
            with self._pending_lock:
                batch = {k: tuple(v) for k, v in self._pending.items()}
                self._pending = {k: [0, 0] for k in self._pending}
            for key, (accepted, rejected) in batch.items():
                response = self.server.heartbeat(HeartbeatRequest(
                    self.service, client_id=self.client_id, key=key, accepted=accepted,
                    rejected=rejected, timestamp=now)).result()
                if key in self.algorithms:
                    self.algorithms[key].sync_global(response.total_accepted_in_window, now)
        return self._io_pool.submit(beat)

    def close(self) -> None:
        self._io_pool.shutdown(wait=True)
        self._callback_pool.shutdown(wait=True)
