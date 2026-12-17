"""
Google interview question: an ordered process logger.
(Live classes "Logger, Part 1" and "Logger, Part 2: Concurrency and Locking")

PROBLEM
    start(process_id, start_time)
    end(process_id, end_time)
    poll()  -> print the log line of the EARLIEST-STARTED process, but only
               once it has ended; otherwise print nothing (return None).
Processes finish in any order, yet logs come out in START order.

    start(1, 1); start(2, 2); start(3, 3)
    end(3, 5); poll() -> None     (1 is still running: it must print first)
    end(1, 7); poll() -> "1 started at 1 and ended at 7"
    end(2, 8); poll() -> "2 ...";  poll() -> "3 ..."

DATA STRUCTURES (Part 1)
* A list/linked list: start is O(1) but end needs a linear search: O(n). ✗
* A map process_id -> Process for O(1) lookup on end().              ✓
* Plus ordering by start time. TreeMap (sorted map, O(log n) and you
  can delete anything) vs heap / priority queue (O(1) peek, O(log n) pop,
  only the top is removable). poll() only ever needs the EARLIEST, so a heap
  is enough.
* Memory note from the class: a long-running early process holds every
  later finished process in memory until it ends.

Time is passed in (start_time / end_time) rather than read from the system
clock, "because later on when we'll be trying to test this function" -
dependency injection.

CONCURRENCY (Part 2)
Many threads call start/end/poll. Options discussed:
* `synchronized` every method (one lock on the whole object) - correct, but
  "locking the whole object limits parallelism".
* Concurrent map + careful locking only around the ordering structure.
* Give each task a future that completes when it is printed, so callers can
  wait for their own log line.
ConcurrentLogger below: lock only around the shared ordering structures,
and a future per process.
"""
from __future__ import annotations

import heapq
import threading
from concurrent.futures import Future
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple


@dataclass
class Process:
    id: str
    start_time: int
    end_time: Optional[int] = None

    def log_line(self) -> str:
        return f"{self.id} started at {self.start_time} and ended at {self.end_time}"


class Logger:
    def __init__(self, output: Callable[[str], None] = print) -> None:
        self.output = output
        self.processes: Dict[str, Process] = {}
        self.queue: List[Tuple[int, str]] = []     # min-heap by start time

    def start(self, process_id: str, start_time: int) -> None:
        if process_id in self.processes:
            raise ValueError(f"process {process_id} already started")
        self.processes[process_id] = Process(process_id, start_time)
        heapq.heappush(self.queue, (start_time, process_id))

    def end(self, process_id: str, end_time: int) -> None:
        self.processes[process_id].end_time = end_time   # O(1) via the map

    def poll(self) -> Optional[str]:
        if not self.queue:
            return None
        _, pid = self.queue[0]
        process = self.processes[pid]
        if process.end_time is None:
            return None                                  # earliest still running
        heapq.heappop(self.queue)
        del self.processes[pid]
        line = process.log_line()
        self.output(line)
        return line


class ConcurrentLogger(Logger):
    """Thread-safe version: one short lock around shared state, plus a
    future per process that completes when its line has been printed."""

    def __init__(self, output: Callable[[str], None] = print) -> None:
        super().__init__(output)
        self._lock = threading.Lock()
        self.printed: Dict[str, Future] = {}

    def start(self, process_id: str, start_time: int) -> "Future[str]":
        with self._lock:
            super().start(process_id, start_time)
            future: Future = Future()
            self.printed[process_id] = future
            return future

    def end(self, process_id: str, end_time: int) -> None:
        with self._lock:
            super().end(process_id, end_time)
        self.drain()

    def poll(self) -> Optional[str]:
        with self._lock:
            line = super().poll()
            if line is not None:
                pid = line.split(" ", 1)[0]
                self.printed.pop(pid).set_result(line)
            return line

    def drain(self) -> None:
        """Print everything that is ready, in start order."""
        while self.poll() is not None:
            pass
