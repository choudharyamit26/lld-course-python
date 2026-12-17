"""
EventBus - the PUBLISHER / SUBSCRIBER model.

The problem: after a win, the game code called the email service AND the
SMS service. When an event occurs, several parties may be interested in it. Tomorrow an in-app notification
would mean copy-pasting again into game code.

Step 1: put events on a shared list; consumers POLL it in a loop with
        sleep(1). Rejected: consumption logic pollutes the class doing the consuming. WHEN to consume
        and WHAT to do with an event are different concerns.
Step 2: an EventBus with publish() and subscribe(). A subscriber is just a
        callback (call this function when something happens).

Benefits:
  * The publisher has no idea who consumes its events.
  * A new subscriber can be added with a single line of code.
  * Subscribers don't care whether delivery is push or pull.

This is the in-memory, synchronous version from the game engine series (part 1). The
machine-coding Event Bus (part 2) adds topics, threads, ordering, retries,
pull subscribers and a dead letter queue.
"""
from collections import defaultdict
from typing import Callable, DefaultDict, List, Optional

from .event import Event

Subscriber = Callable[[Event], None]

ALL = "*"


class EventBus:
    def __init__(self) -> None:
        # event type -> subscribers (ALL = interested in every type)
        self._subscribers: DefaultDict[str, List[Subscriber]] = defaultdict(list)
        self.published: List[Event] = []          # handy for tests / audit

    def subscribe(self, subscriber: Subscriber, event_type: Optional[str] = None) -> None:
        self._subscribers[event_type or ALL].append(subscriber)

    def publish(self, event: Event) -> None:
        self.published.append(event)
        for subscriber in self._subscribers[event.type] + self._subscribers[ALL]:
            subscriber(event)       # push: the bus calls the subscriber
