"""
Event - immutable.

Events are immutable, so deletes and updates are not allowed. Need a correction? Publish a NEW event (popular in financial
systems: an append-only log, no mutation ever).

An event has an id, a name (type) and free-form attributes, plus the time it
was created. FailureEvent wraps an event that could not be delivered, with
the error and the failure time - it goes to the dead letter queue.
"""
import uuid
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping, Optional

from .ids import EventID, Timestamp


@dataclass(frozen=True)
class Event:
    id: EventID
    name: str
    attributes: Mapping[str, str]
    timestamp: Timestamp

    def __post_init__(self) -> None:
        # Freeze the attributes too, so the event is immutable all the way down.
        object.__setattr__(self, "attributes", MappingProxyType(dict(self.attributes)))


@dataclass(frozen=True)
class FailureEvent(Event):
    error: Optional[BaseException] = None
    failure_timestamp: Optional[Timestamp] = None
    original_id: Optional[EventID] = None

    @staticmethod
    def of(event: Event, error: BaseException, failed_at: Timestamp) -> "FailureEvent":
        return FailureEvent(EventID(str(uuid.uuid4())), event.name, event.attributes,
                            event.timestamp, error, failed_at, event.id)
