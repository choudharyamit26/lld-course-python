"""
Cache - machine coding problem 2.

REQUIREMENTS (CRUD model, step 1)
  Read     get(key)
  Create / Update   set(key, value) with a WRITE POLICY (write-through / write-back)
  Delete   only by the cache itself: EXPIRY (too old) or REPLACEMENT when full
           (LRU or LFU)
  Guarantee  READ YOUR OWN WRITES: once your set() has been acknowledged, your
             later get() sees it.
  Extras   request collapsing, hot loading (prefetch), events for analytics.

HOW EACH REQUIREMENT IS MET
1. ASYNC API : get/set return a concurrent.futures.Future at once.
   The thread that read the request from the socket is free again; slow
   database calls don't cause head-of-line blocking.

2. THREAD PER KEY : every operation on a key runs on
   executor[hash(key) % pool_size], a SINGLE-threaded executor. A thread
   runs its tasks in order, so for one key: set then get => get sees the set.
   Both data locality and sequential execution are necessary. (Many keys still run in parallel on other threads.)
   Locks were the alternative; a lock holder can stall or die while holding
   it: it can write half an update and then die.

3. TWO INDEXES for fast eviction (Code #2):
     expiry queue   - heap by load time
     priority queue - heap by access details: LRU = last access time;
                      LFU = access count, ties broken by LRU
   Python's heapq can't update or delete in the middle, so we use LAZY
   DELETION: push a new entry on every change and, when popping, skip entries
   that no longer match the live record. (This series uses Java's
   ConcurrentSkipListMap / PriorityQueue.)

4. EVICTION ORDER (Code #3): when the cache is full, first drop EXPIRED
   records (they are useless anyway), and only if still full evict by
   priority. A record found expired on get() is reloaded.

5. REQUEST COLLAPSING (Code #4): many concurrent get(k) calls for a key
   share ONE future - so one data source load serves them all. A set(k)
   removes the shared future so later gets queue behind the write (keeps
   read-your-writes).

6. HOT LOADING (Code #4): keys given at construction are loaded immediately.

Shared structures (the dict and the two heaps) are touched by different key
threads, so short critical sections are guarded by one lock. Slow work (data
source calls) always happens OUTSIDE the lock.
"""
from __future__ import annotations

import heapq
import itertools
import threading
from concurrent.futures import Future, ThreadPoolExecutor, wait
from typing import Any, Dict, Hashable, Iterable, List, Optional, Tuple

from .data_source import DataSource
from .models import (AccessDetails, Event, Eviction, EvictionAlgorithm, EvictionType, Load,
                     PersistAlgorithm, Record, Update, Write)
from .timer import Timer


class Cache:
    def __init__(self,
                 data_source: DataSource,
                 maximum_size: int = 1000,
                 persist_algorithm: PersistAlgorithm = PersistAlgorithm.WRITE_THROUGH,
                 eviction_algorithm: EvictionAlgorithm = EvictionAlgorithm.LRU,
                 expiry_time_ms: Optional[int] = None,
                 keys_to_eagerly_load: Iterable[Hashable] = (),
                 timer: Optional[Timer] = None,
                 pool_size: int = 4) -> None:
        if maximum_size < 1:
            raise ValueError("maximum_size must be >= 1")
        self.data_source = data_source
        self.maximum_size = maximum_size
        self.persist_algorithm = persist_algorithm
        self.eviction_algorithm = eviction_algorithm
        self.expiry_time_ms = expiry_time_ms
        self.timer = timer or Timer()

        self._executors = [ThreadPoolExecutor(max_workers=1, thread_name_prefix=f"key-{i}")
                           for i in range(pool_size)]
        self._background = ThreadPoolExecutor(max_workers=2, thread_name_prefix="write-back")

        self._lock = threading.Lock()
        self._cache: Dict[Hashable, Record] = {}
        self._expiry_queue: List[Tuple[int, int, Hashable]] = []
        self._priority_queue: List[Tuple[Tuple[int, ...], int, Hashable, AccessDetails]] = []
        self._pending_gets: Dict[Hashable, Future] = {}
        self._seq = itertools.count()                 # heap tie-breaker
        self.events: List[Event] = []

        # Hot loading: prefetch on start-up for faster first responses.
        self._hot_loads = [self._executor_for(k).submit(self._get_in_thread, k)
                           for k in keys_to_eagerly_load]

    # ================================================================ API
    def get(self, key: Hashable) -> Future:
        with self._lock:
            pending = self._pending_gets.get(key)
            if pending is not None:                    # request collapsing
                return pending
            future = self._executor_for(key).submit(self._get_in_thread, key)
            self._pending_gets[key] = future
        future.add_done_callback(lambda f, k=key: self._forget_pending(k, f))
        return future

    def set(self, key: Hashable, value: Any) -> Future:
        with self._lock:
            # Later get()s must not reuse a read queued BEFORE this write.
            self._pending_gets.pop(key, None)
            return self._executor_for(key).submit(self._set_in_thread, key, value)

    def wait_for_hot_load(self) -> None:
        wait(self._hot_loads)

    def size(self) -> int:
        with self._lock:
            return len(self._cache)

    def close(self) -> None:
        for executor in self._executors:
            executor.shutdown(wait=True)
        self._background.shutdown(wait=True)

    def __enter__(self) -> "Cache":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # =================================================== per-key thread work
    def _executor_for(self, key: Hashable) -> ThreadPoolExecutor:
        return self._executors[hash(key) % len(self._executors)]

    def _forget_pending(self, key: Hashable, future: Future) -> None:
        with self._lock:
            if self._pending_gets.get(key) is future:
                del self._pending_gets[key]

    def _get_in_thread(self, key: Hashable) -> Any:
        now = self.timer.now()
        with self._lock:
            record = self._cache.get(key)
            if record is not None and not self._is_expired(record, now):
                record = record.touched(now)                  # update access details
                self._cache[key] = record
                self._push_priority(record)
                return record.value
            if record is not None:                            # expired: drop it
                self._remove(key, EvictionType.EXPIRY, now)
        value = self.data_source.load(key)                    # slow: outside the lock
        self._add_to_cache(key, value, self.timer.now(), Load(key, now))
        return value

    def _set_in_thread(self, key: Hashable, value: Any) -> None:
        now = self.timer.now()
        with self._lock:
            event: Event = Update(key, now) if key in self._cache else Write(key, now)
        if self.persist_algorithm is PersistAlgorithm.WRITE_THROUGH:
            # Persist first; only if it succeeds update the cache. A failure
            # raises inside this future and the cache stays unchanged.
            self.data_source.persist(key, value, now)
            self._add_to_cache(key, value, now, event)
        else:
            # WRITE_BACK: cache first (the caller's future completes fast),
            # persist in the background. Risk: lost if we crash before it runs.
            self._add_to_cache(key, value, now, event)
            self._background.submit(self.data_source.persist, key, value, now)

    # ====================================================== shared structures
    def _add_to_cache(self, key: Hashable, value: Any, now: int, event: Event) -> None:
        with self._lock:
            existing = self._cache.get(key)
            if existing is None:
                self._make_room(now)
                access = AccessDetails(access_count=1, last_access_time=now)
            else:
                access = existing.access_details.touched(now)
            record = Record(key, value, load_time=now, access_details=access)
            self._cache[key] = record
            heapq.heappush(self._expiry_queue, (record.load_time, next(self._seq), key))
            self._push_priority(record)
            self.events.append(event)

    def _make_room(self, now: int) -> None:
        """Lock held. Expired records go first; then evict by priority."""
        while self._expiry_queue and self.expiry_time_ms is not None:
            load_time, _, key = self._expiry_queue[0]
            if load_time >= now - self.expiry_time_ms:
                break                                         # oldest isn't expired: stop
            heapq.heappop(self._expiry_queue)
            live = self._cache.get(key)
            if live is not None and live.load_time == load_time:   # skip stale heap entries
                self._remove(key, EvictionType.EXPIRY, now)
        while len(self._cache) >= self.maximum_size and self._priority_queue:
            _, _, key, access = heapq.heappop(self._priority_queue)
            live = self._cache.get(key)
            if live is not None and live.access_details == access:  # lazy deletion check
                self._remove(key, EvictionType.REPLACEMENT, now)

    def _push_priority(self, record: Record) -> None:
        a = record.access_details
        if self.eviction_algorithm is EvictionAlgorithm.LRU:
            sort_key = (a.last_access_time,)
        else:  # LFU, ties broken by least recently used
            sort_key = (a.access_count, a.last_access_time)
        heapq.heappush(self._priority_queue, (sort_key, next(self._seq), record.key, a))

    def _remove(self, key: Hashable, eviction_type: EvictionType, now: int) -> None:
        del self._cache[key]
        self.events.append(Eviction(key, now, eviction_type))

    def _is_expired(self, record: Record, now: int) -> bool:
        return self.expiry_time_ms is not None and record.load_time < now - self.expiry_time_ms
