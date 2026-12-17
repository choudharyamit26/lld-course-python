"""
Data access.

DBConnector - a mocked database: two in-memory "tables".

DAO (Data Access Object) - "separate out common data access patterns": many
controllers may read/write the same tables in different ways; the DAO is
the one place that knows how. It also owns ITS OWN THREAD POOL: database
calls are I/O and must never run on the thread that reads requests
("Otherwise our service is going to stop answering requests"). Every DAO
method returns a Future.

This series also suggests defining the service contract in Thrift (or
similar) and generating request/response code instead of hand-writing it.
"""
import threading
from collections import defaultdict, deque
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Deque, Dict, Optional, Tuple

from ratelimiter.common import ServiceConfig, TimeUnit


class DBConnector:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        # service_config table: (service, key) -> ServiceConfig
        self.service_config: Dict[Tuple[str, str], ServiceConfig] = {}
        # key_metrics table: (service, key) -> deque of (timestamp, accepted count)
        self.key_metrics: Dict[Tuple[str, str], Deque[Tuple[int, int]]] = defaultdict(deque)


class ConfigDAO:
    def __init__(self, db: DBConnector, pool: ThreadPoolExecutor) -> None:
        self.db, self.pool = db, pool

    def update_limit(self, service: str, key: str, limit: int, unit: TimeUnit) -> "Future[None]":
        def write() -> None:
            with self.db.lock:
                self.db.service_config[(service, key)] = ServiceConfig(service, key, limit, unit)
        return self.pool.submit(write)

    def read_config(self, service: str, key: str) -> "Future[Optional[ServiceConfig]]":
        def read() -> Optional[ServiceConfig]:
            with self.db.lock:
                return self.db.service_config.get((service, key))
        return self.pool.submit(read)


class MetricsDAO:
    def __init__(self, db: DBConnector, pool: ThreadPoolExecutor) -> None:
        self.db, self.pool = db, pool

    def record_and_count(self, service: str, key: str, accepted: int, timestamp: int,
                         window_ms: int) -> "Future[int]":
        """Add this client's batch and return the total across ALL clients
        within the window (old entries are dropped)."""
        def run() -> int:
            with self.db.lock:
                entries = self.db.key_metrics[(service, key)]
                if accepted:
                    entries.append((timestamp, accepted))
                while entries and entries[0][0] <= timestamp - window_ms:
                    entries.popleft()
                return sum(count for _, count in entries)
        return self.pool.submit(run)
