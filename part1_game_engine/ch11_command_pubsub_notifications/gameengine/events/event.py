"""
Event - what happened, published to the event bus.

This series first made an abstract Event with subclasses WinEvent and
ActivityEvent (a bare "event" is too vague; a "win event" is meaningful). Once the event became the object passed to every command
constructor, it was simpler to make Event concrete with a `type` field:
it is no longer abstract; the kind of event is passed as a field.

Event carries everything a notification needs (user, message, link) so
consumers don't call back into the game. A missing link is None.

Note how close this is to a COMMAND: "Partly because event buses and message
queues have become so popular... this command is instead called a message or
it's called an event."
"""
from dataclasses import dataclass
from typing import Optional

from gameengine.user import User


class EventType:
    WIN = "WIN"
    ACTIVITY = "ACTIVITY"


@dataclass(frozen=True)
class Event:
    user: User
    message: str
    link: Optional[str]
    type: str
