"""
Cache tests - one per requirement. Time is injected with SettableTimer so
expiry and LRU/LFU ordering are deterministic.
"""
import threading
import unittest

from cache import CacheBuilder, InMemoryDataSource, SettableTimer
from cache.models import (EvictionAlgorithm, EvictionType, Eviction, Load, PersistAlgorithm,
                          Update, Write)


def build(ds=None, timer=None, **kw):
    b = CacheBuilder().data_source(ds or InMemoryDataSource({"a": 1, "b": 2, "c": 3, "d": 4}))
    b.timer(timer or SettableTimer())
    for name, value in kw.items():
        getattr(b, name)(value)
    return b.build()


class GetSetTest(unittest.TestCase):
    def test_miss_loads_from_data_source_then_hits(self):
        ds = InMemoryDataSource({"a": 1})
        with build(ds) as cache:
            self.assertEqual(cache.get("a").result(), 1)
            self.assertEqual(cache.get("a").result(), 1)
        self.assertEqual(ds.loads, ["a"])                    # second get was a hit

    def test_read_your_own_writes(self):
        with build() as cache:
            for i in range(200):
                cache.set("a", i)
                self.assertEqual(cache.get("a").result(), i)  # never an older value

    def test_events(self):
        with build() as cache:
            cache.get("a").result()
            cache.set("a", 10).result()
            cache.set("z", 1).result()
            kinds = [type(e) for e in cache.events]
        self.assertEqual(kinds, [Load, Update, Write])


class WritePolicyTest(unittest.TestCase):
    def test_write_through_persists_before_returning(self):
        ds = InMemoryDataSource()
        with build(ds, persist_algorithm=PersistAlgorithm.WRITE_THROUGH) as cache:
            cache.set("k", "v").result()
            self.assertEqual(ds.persists, [("k", "v")])      # already in the DB

    def test_write_back_returns_before_persisting(self):
        ds = InMemoryDataSource(delay_s=0.2)
        with build(ds, persist_algorithm=PersistAlgorithm.WRITE_BACK) as cache:
            cache.set("k", "v").result()
            self.assertEqual(ds.persists, [])                # not yet in the DB
            self.assertEqual(cache.get("k").result(), "v")   # but readable from cache
        self.assertEqual(ds.persists, [("k", "v")])          # flushed on close


class EvictionTest(unittest.TestCase):
    def test_lru_evicts_least_recently_used(self):
        timer = SettableTimer()
        with build(timer=timer, maximum_size=2, eviction_algorithm=EvictionAlgorithm.LRU) as c:
            c.get("a").result(); timer.advance(1)
            c.get("b").result(); timer.advance(1)
            c.get("a").result(); timer.advance(1)           # a is now more recent than b
            c.get("c").result()                             # full -> evict b
            evicted = [e.key for e in c.events if isinstance(e, Eviction)]
        self.assertEqual(evicted, ["b"])

    def test_lfu_evicts_least_frequently_used_ties_by_lru(self):
        timer = SettableTimer()
        with build(timer=timer, maximum_size=3, eviction_algorithm=EvictionAlgorithm.LFU) as c:
            for key in ["a", "a", "a", "b", "c"]:           # a:3, b:1, c:1 (b older)
                c.get(key).result(); timer.advance(1)
            c.get("d").result()                             # evict b (tie with c, b is LRU)
            evicted = [e.key for e in c.events if isinstance(e, Eviction)]
        self.assertEqual(evicted, ["b"])

    def test_expired_records_are_evicted_before_useful_ones(self):
        timer = SettableTimer()
        with build(timer=timer, maximum_size=2, expiry_time_ms=100) as c:
            c.get("a").result()
            timer.advance(90)
            c.get("b").result()
            timer.advance(20)                               # a loaded 110 ms ago: expired
            c.get("c").result()
            evictions = [(e.key, e.type) for e in c.events if isinstance(e, Eviction)]
        self.assertEqual(evictions, [("a", EvictionType.EXPIRY)])

    def test_expired_record_is_reloaded_on_get(self):
        timer, ds = SettableTimer(), InMemoryDataSource({"a": 1})
        with build(ds, timer=timer, expiry_time_ms=100) as c:
            c.get("a").result()
            ds.data["a"] = 2                                # DB changed
            timer.advance(101)
            self.assertEqual(c.get("a").result(), 2)
        self.assertEqual(ds.loads, ["a", "a"])


class ConcurrencyTest(unittest.TestCase):
    def test_request_collapsing(self):
        ds = InMemoryDataSource({"a": 1}, delay_s=0.2)
        with build(ds) as cache:
            futures = [cache.get("a") for _ in range(20)]  # all while the load is running
            self.assertEqual({f.result() for f in futures}, {1})
        self.assertEqual(ds.loads, ["a"])                   # ONE database call

    def test_get_returns_a_future_immediately(self):
        ds = InMemoryDataSource({"a": 1}, delay_s=0.3)
        with build(ds) as cache:
            future = cache.get("a")
            self.assertFalse(future.done())                 # caller's thread wasn't blocked
            self.assertEqual(future.result(), 1)

    def test_many_threads_many_keys(self):
        with build(InMemoryDataSource(), maximum_size=10_000, pool_size=8) as cache:
            def worker(n):
                for i in range(100):
                    key = f"{n}-{i}"
                    cache.set(key, i)
                    assert cache.get(key).result() == i
            threads = [threading.Thread(target=worker, args=(n,)) for n in range(8)]
            for t in threads: t.start()
            for t in threads: t.join()
            self.assertEqual(cache.size(), 800)


class HotLoadingTest(unittest.TestCase):
    def test_keys_are_prefetched(self):
        ds = InMemoryDataSource({"home": "<html>", "config": {}})
        with build(ds, load_keys_on_start=["home", "config"]) as cache:
            cache.wait_for_hot_load()
            self.assertEqual(sorted(ds.loads), ["config", "home"])
            cache.get("home").result()
        self.assertEqual(len(ds.loads), 2)                  # served from cache


if __name__ == "__main__":
    unittest.main()
