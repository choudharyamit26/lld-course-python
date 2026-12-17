"""
DataSource - what the cache mirrors (usually a database).

"The cache cannot actually have data by itself. It's a small mirror image...
of a database." The interviewer rarely cares about the database, so it is an
interface plus a mock. The mock counts calls and can be slowed down, which
lets the tests prove request collapsing and write policies.

Both methods are BLOCKING here; the Cache runs them on its own threads and
gives callers Futures, so request-reading threads are never blocked.
"""
import threading
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, Hashable, List, Tuple


class DataSource(ABC):
    @abstractmethod
    def load(self, key: Hashable) -> Any: ...

    @abstractmethod
    def persist(self, key: Hashable, value: Any, timestamp: int) -> None: ...


class InMemoryDataSource(DataSource):
    def __init__(self, data: Dict[Hashable, Any] = None, delay_s: float = 0.0) -> None:
        self.data = dict(data or {})
        self.delay_s = delay_s
        self.loads: List[Hashable] = []
        self.persists: List[Tuple[Hashable, Any]] = []
        self._lock = threading.Lock()

    def load(self, key: Hashable) -> Any:
        time.sleep(self.delay_s)
        with self._lock:
            self.loads.append(key)
            return self.data.get(key)

    def persist(self, key: Hashable, value: Any, timestamp: int) -> None:
        time.sleep(self.delay_s)
        with self._lock:
            self.persists.append((key, value))
            self.data[key] = value
