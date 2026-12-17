"""
Calendar event scheduling (live class, April 2023) - a Google Calendar style app.

REQUIREMENTS: create events (one-off or recurring), invite users, get a
user's events in a date range, notifications.

KEY IDEAS FROM THE CLASS
1. NORMALISE the many-to-many users <-> events relation into a separate
   participants(user_id, event_id) table, instead of a list of users inside
   each event (and a list of events inside each user):
       select event_id from participants where user_id = ?
2. CLIENT-GENERATED EVENT IDS can clash between users (two phones both pick
   "42"). Make the identity (owner_id, client_event_id), or let the server
   assign ids.
3. RECURRING EVENTS are a BLUEPRINT (title, link, start, recurrence rule,
   duration) plus INSTANCES computed on demand. You never store "every
   Thursday forever".
4. JUMPING TO A DATE: the recurrence (a cron-like rule) gives the k-th
   occurrence; occurrences are increasing in k, so BINARY SEARCH for the
   first occurrence >= range start, then walk forward. O(log n), no matter
   how far in the future you look.
5. EDITING "THIS AND FOLLOWING" events SPLITS the blueprint in two: the old
   one ends before the split point, a new one starts there with the change.
   Two blueprints let each part carry its own description.

Times are integer minutes since an epoch, to keep the maths visible.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, replace
from typing import Callable, Dict, List, Optional, Set, Tuple

EventKey = Tuple[str, str]           # (owner_id, client_event_id): no cross-user clashes


@dataclass(frozen=True)
class Recurrence:
    """A simple cron-like rule: every `interval` minutes. Any rule works with
    the binary search as long as nth() is increasing in n."""
    interval: int

    def nth(self, start: int, n: int) -> int:
        return start + n * self.interval


@dataclass(frozen=True)
class Blueprint:
    key: EventKey
    title: str
    start: int
    duration: int
    recurrence: Optional[Recurrence] = None
    until: Optional[int] = None       # last allowed start (exclusive) - used by splits
    link: str = ""

    def occurrences(self, range_start: int, range_end: int) -> List[int]:
        if self.recurrence is None:
            return [self.start] if range_start <= self.start < range_end else []
        nth = lambda n: self.recurrence.nth(self.start, n)
        # binary search: first n with nth(n) >= range_start
        lo, hi = 0, 1
        while nth(hi) < range_start:              # exponential search for an upper bound
            hi *= 2
        while lo < hi:
            mid = (lo + hi) // 2
            if nth(mid) < range_start:
                lo = mid + 1
            else:
                hi = mid
        result, n = [], lo
        while nth(n) < range_end and (self.until is None or nth(n) < self.until):
            result.append(nth(n))
            n += 1
        return result


@dataclass(frozen=True)
class Instance:
    key: EventKey
    title: str
    start: int
    end: int
    link: str


class Calendar:
    def __init__(self, notify: Callable[[str, str], None] = lambda user, msg: None) -> None:
        self.blueprints: Dict[EventKey, Blueprint] = {}
        self.participants: Set[Tuple[str, EventKey]] = set()      # (user_id, event key)
        self.notify = notify
        self._split_ids = itertools.count(1)

    # ---------------------------------------------------------------- create
    def create_event(self, owner: str, client_event_id: str, title: str, start: int,
                     duration: int, recurrence: Optional[Recurrence] = None,
                     link: str = "") -> EventKey:
        key = (owner, client_event_id)
        if key in self.blueprints:
            raise ValueError(f"{owner} already has an event {client_event_id}")
        self.blueprints[key] = Blueprint(key, title, start, duration, recurrence, link=link)
        self.participants.add((owner, key))
        return key

    def invite(self, key: EventKey, user: str) -> None:
        self.participants.add((user, key))
        self.notify(user, f"invited to {self.blueprints[key].title}")

    # ------------------------------------------------------------------ read
    def events_for(self, user: str, range_start: int, range_end: int) -> List[Instance]:
        keys = [k for (u, k) in self.participants if u == user]    # the participants "query"
        result = []
        for k in keys:
            bp = self.blueprints[k]
            for s in bp.occurrences(range_start, range_end):
                result.append(Instance(k, bp.title, s, s + bp.duration, bp.link))
        return sorted(result, key=lambda i: i.start)

    # ---------------------------------------------------------------- update
    def update_this_and_following(self, key: EventKey, from_start: int, **changes) -> EventKey:
        """Split the blueprint at `from_start`: past instances keep the old
        details, this and later ones get `changes`. One notification for the
        whole recurrence."""
        old = self.blueprints[key]
        self.blueprints[key] = replace(old, until=from_start)
        new_key = (key[0], f"{key[1]}#split{next(self._split_ids)}")
        self.blueprints[new_key] = replace(old, key=new_key, start=from_start, until=old.until,
                                           **changes)
        for user, k in list(self.participants):
            if k == key:
                self.participants.add((user, new_key))
                self.notify(user, f"recurring event '{old.title}' was updated")
        return new_key
