"""
Subscription - who listens to what, and how.

PULL: the subscriber asks for the next event (poll). The bus remembers an
      index per (topic, subscriber).
PUSH: the bus calls the subscriber's handler as soon as an event is
      published (with retries).

precondition: a filter - "helps code which is pulling these events...
identify whether they are really interested in this event or not". The
the original Java stores it but never calls it; here push and poll both apply it.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable

from .event import Event
from .ids import EntityID, Topic


class SubscriptionType(Enum):
    PULL = "PULL"
    PUSH = "PUSH"


@dataclass(frozen=True)
class Subscription:
    topic: Topic
    subscriber_id: EntityID
    type: SubscriptionType
    precondition: Callable[[Event], bool] = field(default=lambda event: True)
    handler: Callable[[Event], None] = field(default=lambda event: None)
