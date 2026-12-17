"""
Cache models.

Record = the value + when it was loaded + how it has been accessed.

two requirements pull in
different directions:
  * EXPIRY  - kick out records older than X       -> ordered by LOAD time
  * EVICTION when full - kick out the least useful -> ordered by ACCESS
      LRU: least recently used   (last access time)
      LFU: least frequently used (access count; ties -> LRU)
With several ordering parameters, a simple sorted map is not enough. So the cache keeps TWO indexes: an expiry queue (by load
time) and a priority queue (by AccessDetails).

AccessDetails is IMMUTABLE and separate from Record, so it can be used as a
sort key: every access creates a new AccessDetails (count + 1, time = now).
load_time is NOT part of AccessDetails - it belongs to the expiry queue.
"""
from dataclasses import dataclass, replace
from enum import Enum
from typing import Any, Hashable


class EvictionAlgorithm(Enum):
    LRU = "LRU"
    LFU = "LFU"


class PersistAlgorithm(Enum):
    """Write policies.

    WRITE_THROUGH: update the DB synchronously, THEN the cache. Consistent,
                   a little slower. (a good default)
    WRITE_BACK:    update the cache now, persist later/asynchronously. Fewer
                   DB writes (bulk), but data can be LOST if the cache dies
                   before flushing, and other caches see stale data.
    """
    WRITE_THROUGH = "WRITE_THROUGH"
    WRITE_BACK = "WRITE_BACK"


@dataclass(frozen=True)
class AccessDetails:
    access_count: int
    last_access_time: int

    def touched(self, now: int) -> "AccessDetails":
        return replace(self, access_count=self.access_count + 1, last_access_time=now)


@dataclass(frozen=True)
class Record:
    key: Hashable
    value: Any
    load_time: int
    access_details: AccessDetails

    def touched(self, now: int) -> "Record":
        return replace(self, access_details=self.access_details.touched(now))
