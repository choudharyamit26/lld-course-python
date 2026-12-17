"""
Shared between client and server.

TimeUnit: the client should use the same representation of time units as the server. Java's TimeUnit
has NANOSECONDS; if a client could send nanoseconds the server would not
understand. One shared enum with exactly the units both sides support.

ServiceConfig: for this service and this key (request type), allow `limit`
requests per `time_unit`". e.g. ("sms", "otp", 10, SECOND).
"""
from dataclasses import dataclass
from enum import Enum


class TimeUnit(Enum):
    SECOND = 1_000
    MINUTE = 60_000
    HOUR = 3_600_000
    DAY = 86_400_000

    @property
    def millis(self) -> int:
        return self.value


@dataclass(frozen=True)
class ServiceConfig:
    service: str
    key: str               # request type, e.g. "registration", "otp-sms"
    limit: int
    time_unit: TimeUnit

    def __post_init__(self) -> None:
        if self.limit < 0:
            raise ValueError("limit must be >= 0")
