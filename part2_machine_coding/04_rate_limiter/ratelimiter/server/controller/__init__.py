"""
RateLimiterController - the classes that expose all of the service's public APIs.

The server is deliberately SIMPLE: it keeps the STATE (configs, global
counts) and is the single source of truth. The DECISIONS (accept/reject)
are made by the client library inside each service, because asking a remote
server on every request would spend the very capacity you're protecting.

Threading: the controller is called by a request-reading thread, so it
never blocks - it chains work onto the DAO futures and returns a Future.
"Then accept" style continuations must not run on the caller's thread either:
Future.add_done_callback runs on the DAO's thread here.
"""
from concurrent.futures import Future, ThreadPoolExecutor

from ratelimiter.server.dao import ConfigDAO, DBConnector, MetricsDAO
from ratelimiter.server.requests import HeartbeatRequest, ReadConfigRequest, UpdateConfigRequest
from ratelimiter.server.responses import (HeartbeatResponse, ReadConfigResponse,
                                          UpdateConfigResponse)


def _then(source: Future, fn) -> Future:
    """Map a future's result without blocking (like CompletableFuture.thenApply)."""
    out: Future = Future()

    def done(f: Future) -> None:
        try:
            out.set_result(fn(f.result()))
        except BaseException as e:      # propagate errors into the returned future
            out.set_exception(e)

    source.add_done_callback(done)
    return out


def _compose(source: Future, fn) -> Future:
    """Chain a step that itself returns a future (CompletableFuture.thenCompose)."""
    out: Future = Future()

    def first_done(f: Future) -> None:
        try:
            second = fn(f.result())
        except BaseException as e:
            out.set_exception(e)
            return

        def second_done(g: Future) -> None:
            try:
                out.set_result(g.result())
            except BaseException as e:
                out.set_exception(e)
        second.add_done_callback(second_done)

    source.add_done_callback(first_done)
    return out


class RateLimiterController:
    def __init__(self, db: DBConnector = None, db_threads: int = 4) -> None:
        self.db = db or DBConnector()
        self._db_pool = ThreadPoolExecutor(max_workers=db_threads, thread_name_prefix="db")
        self.config_dao = ConfigDAO(self.db, self._db_pool)
        self.metrics_dao = MetricsDAO(self.db, self._db_pool)

    def update_config(self, request: UpdateConfigRequest) -> "Future[UpdateConfigResponse]":
        f = self.config_dao.update_limit(request.service, request.key, request.limit,
                                         request.time_unit)
        return _then(f, lambda _: UpdateConfigResponse(request.request_id))

    def read_config(self, request: ReadConfigRequest) -> "Future[ReadConfigResponse]":
        f = self.config_dao.read_config(request.service, request.key)
        return _then(f, lambda config: ReadConfigResponse(request.request_id, config))

    def heartbeat(self, request: HeartbeatRequest) -> "Future[HeartbeatResponse]":
        # read config -> record metrics -> build response, all without blocking
        def record(config):
            window = config.time_unit.millis if config else 1_000
            counted = self.metrics_dao.record_and_count(request.service, request.key,
                                                        request.accepted, request.timestamp, window)
            return _then(counted, lambda total: HeartbeatResponse(request.request_id, total, config))

        return _compose(self.config_dao.read_config(request.service, request.key), record)

    def close(self) -> None:
        self._db_pool.shutdown(wait=True)
