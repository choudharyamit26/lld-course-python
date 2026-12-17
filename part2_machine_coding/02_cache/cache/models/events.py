"""
Cache events (requirement: "Anytime there's a load, or on an evict, or a
replacement... you create an object which is of that type, and then you send
it to a log... or on a message queue to a downstream system", e.g. analytics).
"""
from dataclasses import dataclass
from enum import Enum
from typing import Hashable


class EvictionType(Enum):
    EXPIRY = "EXPIRY"
    REPLACEMENT = "REPLACEMENT"


@dataclass(frozen=True)
class Event:
    key: Hashable
    timestamp: int


@dataclass(frozen=True)
class Load(Event):
    """Value pulled from the data source into the cache."""


@dataclass(frozen=True)
class Update(Event):
    """Key updated by a set()."""


@dataclass(frozen=True)
class Write(Event):
    """New key written into the cache by a set()."""


@dataclass(frozen=True)
class Eviction(Event):
    type: EvictionType
