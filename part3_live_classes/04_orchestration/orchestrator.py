"""
Orchestration service (live class, April 2023).

PROBLEM: a request describes a series of calls with DEPENDENCIES
("call B and C after A; D needs B and C"). The orchestrator must:
  1. VALIDATE the request (unknown services, missing dependencies, cycles);
  2. DECODE it into an executable plan;
  3. look services up in a SERVICE REGISTRY (name -> how to call it);
  4. CALL them - independent calls in parallel, dependent calls after their
     inputs are ready - passing outputs along.
The class also covers LOCKING for the registry: reads are frequent, writes
(registering/updating a service) are rare -> a readers-writer lock lets many
readers in at once and gives writers exclusive access.

DESIGN
  Step            - name, service, depends_on
  Validator       - checks + Kahn's topological sort (detects cycles)
  ServiceRegistry - name -> callable, guarded by a ReadWriteLock
  Orchestrator    - runs steps on a thread pool; each step starts when all
                    its dependencies' futures are done (no global waves, so a
                    slow branch doesn't hold up an independent one)
"""
from __future__ import annotations

import threading
from collections import deque
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Tuple

Service = Callable[[Dict[str, Any]], Any]      # receives its dependencies' outputs


@dataclass(frozen=True)
class Step:
    name: str
    service: str
    depends_on: Tuple[str, ...] = ()


class ValidationError(Exception):
    pass


class ReadWriteLock:
    """Many readers OR one writer. (Writers may wait while readers keep
    arriving - fine for a rarely-written registry.)"""

    def __init__(self) -> None:
        self._readers = 0
        self._cond = threading.Condition()

    def acquire_read(self) -> None:
        with self._cond:
            self._readers += 1

    def release_read(self) -> None:
        with self._cond:
            self._readers -= 1
            if self._readers == 0:
                self._cond.notify_all()

    def acquire_write(self) -> None:
        self._cond.acquire()
        while self._readers > 0:
            self._cond.wait()

    def release_write(self) -> None:
        self._cond.release()


class ServiceRegistry:
    def __init__(self) -> None:
        self._services: Dict[str, Service] = {}
        self._lock = ReadWriteLock()

    def register(self, name: str, service: Service) -> None:
        self._lock.acquire_write()
        try:
            self._services[name] = service
        finally:
            self._lock.release_write()

    def get(self, name: str) -> Service:
        self._lock.acquire_read()
        try:
            if name not in self._services:
                raise ValidationError(f"unknown service {name!r}")
            return self._services[name]
        finally:
            self._lock.release_read()

    def has(self, name: str) -> bool:
        try:
            self.get(name)
            return True
        except ValidationError:
            return False


class Validator:
    @staticmethod
    def validate(steps: List[Step], registry: ServiceRegistry) -> List[Step]:
        """Return the steps in a valid execution order, or raise."""
        by_name = {s.name: s for s in steps}
        if len(by_name) != len(steps):
            raise ValidationError("duplicate step names")
        for s in steps:
            if not registry.has(s.service):
                raise ValidationError(f"step {s.name}: unknown service {s.service!r}")
            for d in s.depends_on:
                if d not in by_name:
                    raise ValidationError(f"step {s.name}: unknown dependency {d!r}")
        # Kahn's algorithm: repeatedly take steps with no unmet dependencies.
        indegree = {s.name: len(s.depends_on) for s in steps}
        children: Dict[str, List[str]] = {s.name: [] for s in steps}
        for s in steps:
            for d in s.depends_on:
                children[d].append(s.name)
        ready = deque(n for n, k in indegree.items() if k == 0)
        order: List[Step] = []
        while ready:
            n = ready.popleft()
            order.append(by_name[n])
            for c in children[n]:
                indegree[c] -= 1
                if indegree[c] == 0:
                    ready.append(c)
        if len(order) != len(steps):
            raise ValidationError("dependency cycle detected")
        return order


class Orchestrator:
    def __init__(self, registry: ServiceRegistry, threads: int = 8) -> None:
        self.registry = registry
        self.pool = ThreadPoolExecutor(max_workers=threads)

    def run(self, steps: List[Step]) -> Dict[str, Any]:
        order = Validator.validate(steps, self.registry)
        futures: Dict[str, Future] = {}
        for step in order:                       # dependencies are created first
            futures[step.name] = self._schedule(step, {d: futures[d] for d in step.depends_on})
        return {name: f.result() for name, f in futures.items()}

    def _schedule(self, step: Step, deps: Dict[str, Future]) -> Future:
        result: Future = Future()
        remaining = [len(deps)]
        lock = threading.Lock()

        def launch() -> None:
            def call() -> None:
                try:
                    inputs = {d: f.result() for d, f in deps.items()}
                    result.set_result(self.registry.get(step.service)(inputs))
                except BaseException as e:            # a failed dependency fails this step
                    result.set_exception(e)
            self.pool.submit(call)

        def dep_done(_: Future) -> None:
            with lock:
                remaining[0] -= 1
                go = remaining[0] == 0
            if go:
                launch()

        if not deps:
            launch()
        for f in deps.values():
            f.add_done_callback(dep_done)
        return result

    def close(self) -> None:
        self.pool.shutdown(wait=True)
