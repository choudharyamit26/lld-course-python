"""
CacheBuilder - the cache has many optional settings, so it gets a Builder
(same reasoning as GameInfoBuilder in part 1, chapter 5): one method per
setting, sensible defaults, validation in build().

    cache = (CacheBuilder()
             .data_source(db)
             .maximum_size(500)
             .eviction_algorithm(EvictionAlgorithm.LFU)
             .persist_algorithm(PersistAlgorithm.WRITE_BACK)
             .expiry_time_ms(60_000)
             .load_keys_on_start(["home", "config"])
             .build())
"""
from typing import Hashable, Iterable, Optional

from .cache import Cache
from .data_source import DataSource
from .models import EvictionAlgorithm, PersistAlgorithm
from .timer import Timer


class CacheBuilder:
    def __init__(self) -> None:
        self._data_source: Optional[DataSource] = None
        self._maximum_size = 1000
        self._persist = PersistAlgorithm.WRITE_THROUGH
        self._eviction = EvictionAlgorithm.LRU
        self._expiry_time_ms: Optional[int] = None
        self._keys: Iterable[Hashable] = ()
        self._timer: Optional[Timer] = None
        self._pool_size = 4

    def data_source(self, value: DataSource) -> "CacheBuilder":
        self._data_source = value
        return self

    def maximum_size(self, value: int) -> "CacheBuilder":
        self._maximum_size = value
        return self

    def persist_algorithm(self, value: PersistAlgorithm) -> "CacheBuilder":
        self._persist = value
        return self

    def eviction_algorithm(self, value: EvictionAlgorithm) -> "CacheBuilder":
        self._eviction = value
        return self

    def expiry_time_ms(self, value: int) -> "CacheBuilder":
        self._expiry_time_ms = value
        return self

    def load_keys_on_start(self, keys: Iterable[Hashable]) -> "CacheBuilder":
        self._keys = list(keys)
        return self

    def timer(self, value: Timer) -> "CacheBuilder":
        self._timer = value
        return self

    def pool_size(self, value: int) -> "CacheBuilder":
        self._pool_size = value
        return self

    def build(self) -> Cache:
        if self._data_source is None:
            raise ValueError("a cache needs a data source")
        return Cache(self._data_source, self._maximum_size, self._persist, self._eviction,
                     self._expiry_time_ms, self._keys, self._timer, self._pool_size)
