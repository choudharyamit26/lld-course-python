"""
Event bus models.

WRAPPER CLASSES
The first version used `str` everywhere: Dict[str, List[Event]],
Dict[str, Dict[str, int]]... Every map is keyed by plain strings, which is a clear opportunity for improvement.
A topic name, a subscriber id and an event id are all strings - pass one
where the other was expected and nothing complains. Tiny wrapper types
(Topic, EntityID, EventID, Timestamp, Index) make the code readable AND
type safe: a type checker (mypy/pyright) flags Topic vs EntityID mix-ups,
and the map types document themselves:
    Dict[Topic, Dict[EntityID, Index]]   vs   Dict[str, Dict[str, int]]
They are frozen dataclasses: immutable and hashable, so safe as map keys.
"""
from .ids import EntityID, EventID, Index, Timestamp, Topic
from .event import Event, FailureEvent
from .subscription import Subscription, SubscriptionType

__all__ = ["Topic", "EntityID", "EventID", "Timestamp", "Index", "Event", "FailureEvent",
           "Subscription", "SubscriptionType"]
