"""
KeyedExecutor.

A Keyed Executor assigns tasks to particular threads by key.

    executor = executors[hash(key) % n]      # n single-threaded executors

Tasks with the SAME key always run on the same thread, so they run in the
order they were submitted (ordering). Tasks with different keys spread over
the threads and run in parallel (speed). This is how the bus gets CAUSAL
ORDERING: order only the tasks that depend on each other.

Same as the Java version: submit() for fire-and-forget work, get() for work
that returns a value. Both return a Future.
"""
from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable, Hashable, List, TypeVar

T = TypeVar("T")


class KeyedExecutor:
    def __init__(self, threads: int) -> None:
        self._executors: List[ThreadPoolExecutor] = [
            ThreadPoolExecutor(max_workers=1, thread_name_prefix=f"bus-{i}")
            for i in range(threads)]

    def _for(self, key: Hashable) -> ThreadPoolExecutor:
        return self._executors[hash(key) % len(self._executors)]

    def submit(self, key: Hashable, task: Callable[[], None]) -> "Future[None]":
        return self._for(key).submit(task)

    def get(self, key: Hashable, task: Callable[[], T]) -> "Future[T]":
        return self._for(key).submit(task)

    def shutdown(self) -> None:
        for executor in self._executors:
            executor.shutdown(wait=True)
