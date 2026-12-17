"""Wrapper value types (see models/__init__.py for why)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Topic:
    """A named stream of events ("partitioning events into separate queues
    depending on their type is called a topic")."""
    name: str


@dataclass(frozen=True)
class EntityID:
    """Id of a publisher or subscriber."""
    id: str


@dataclass(frozen=True)
class EventID:
    id: str


@dataclass(frozen=True, order=True)
class Timestamp:
    """order=True gives <, > so timestamps can be searched in sorted order."""
    val: int


@dataclass(frozen=True)
class Index:
    """Position of an event in a topic's log. Immutable: increment() returns
    a new Index (like this series' Index.increment())."""
    val: int

    def increment(self) -> "Index":
        return Index(self.val + 1)
