"""Responses - each carries the id of the request it answers."""
from dataclasses import dataclass
from typing import Optional

from ratelimiter.common import ServiceConfig


@dataclass(frozen=True)
class Response:
    request_id: str


@dataclass(frozen=True)
class UpdateConfigResponse(Response):
    """Returns nothing yet - "we have it in case you want to return something"."""


@dataclass(frozen=True)
class ReadConfigResponse(Response):
    config: Optional[ServiceConfig]


@dataclass(frozen=True)
class HeartbeatResponse(Response):
    """The GLOBAL picture: requests accepted across all client instances in
    the current window, so each client can adjust."""
    total_accepted_in_window: int
    config: Optional[ServiceConfig]
