"""
Requests accepted by the server.

Every request has a service name and an id, so they share an abstract base.
This series explicitly chooses INHERITANCE here: composition does not fit: an update request does not HAVE a request, it IS a request. (is-a -> inheritance, has-a -> composition.)

The response to a request carries the same id, so logs can join them.
"""
import uuid
from dataclasses import dataclass, field

from ratelimiter.common import TimeUnit


@dataclass(frozen=True)
class Request:
    service: str
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()), kw_only=True)


@dataclass(frozen=True)
class UpdateConfigRequest(Request):
    key: str
    limit: int
    time_unit: TimeUnit


@dataclass(frozen=True)
class ReadConfigRequest(Request):
    key: str


@dataclass(frozen=True)
class HeartbeatRequest(Request):
    """Sent by every client instance: "these many requests have been accepted
    for this key by this service" since the last heartbeat (batched, not one
    call per request - that would waste bandwidth)."""
    client_id: str
    key: str
    accepted: int
    rejected: int
    timestamp: int
