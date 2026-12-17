"""
EventBus - machine coding problem 3.

REQUIREMENTS
  * multiple publishers and subscribers, multiple TOPICS
  * PUSH and PULL subscribers
  * NO deletes or updates: events are immutable, the log is append-only
  * replay: move a subscriber's position to "after event X" or "after time T"
  * retries with a pluggable algorithm, then a DEAD LETTER QUEUE
  * idempotency: publishing the same event id twice is accepted only once
  * ORDERING - the hardest part
      (credit 100 then debit 100 is fine; the other order is illegal)

THE MECHANICS
Concurrency comes from the KeyedExecutor; the KEY decides what is ordered:
  publish / subscribe          key = topic
        -> all writes to a topic are totally ordered, across publishers
           ("a much stronger ordering")
  poll / push / set_index_*    key = (topic, subscriber)
        -> reads are ordered per subscriber per topic, and different
           subscribers / topics run in parallel ("a much weaker ordering")
"Use the finest key the guarantee allows."

DATA STRUCTURES
  buses              Topic -> list of Event           (the append-only log)
  subscriptions      Topic -> set of Subscription
  subscriber_indexes Topic -> {EntityID -> Index}     next event to read
  event_index        Topic -> {EventID -> Index}      O(1) "after event X"
  timestamp_index    Topic -> sorted [(Timestamp, Index)]  O(log n) "after time T"
Only subscriber_indexes changes after publishing; the other indexes never
change because events are immutable.

FIXES vs this series' Java (found while porting; each has a test):
  1. retries slept after recursing (see retry_algorithm.py)
  2. subscribe() ran on the topic thread but poll() on (topic, subscriber):
     a poll right after subscribe could run first and crash. Here
     subscribe() still registers on the topic thread (so the start index is
     consistent with queued publishes) but WAITS for that task before
     returning, so a following poll always finds the index.
     (Don't call subscribe() from inside a handler running on that topic's
     thread - it would wait for itself.)
  3. the precondition filter was never applied
  4. idempotency (a stated requirement) was not implemented
"""
from __future__ import annotations

import bisect
import logging
import threading
from concurrent.futures import Future
from typing import Dict, List, Optional, Set, Tuple

from .exceptions import (EventNotFoundException, RetryLimitExceededException,
                         TopicNotFoundException)
from .models import (EntityID, Event, EventID, FailureEvent, Index, Subscription,
                     SubscriptionType, Timestamp, Topic)
from .retry import RetryAlgorithm
from .utils import KeyedExecutor, Timer

log = logging.getLogger(__name__)


class EventBus:
    def __init__(self, threads: int, retry_algorithm: RetryAlgorithm,
                 dead_letter_queue: Optional["EventBus"] = None,
                 timer: Optional[Timer] = None) -> None:
        self.executor = KeyedExecutor(threads)
        self.retry_algorithm = retry_algorithm
        self.dead_letter_queue = dead_letter_queue
        self.timer = timer or Timer()
        self._lock = threading.Lock()          # guards registration of maps
        self.buses: Dict[Topic, List[Event]] = {}
        self.subscriptions: Dict[Topic, Set[Subscription]] = {}
        self.subscriber_indexes: Dict[Topic, Dict[EntityID, Index]] = {}
        self.event_index: Dict[Topic, Dict[EventID, Index]] = {}
        self.timestamp_index: Dict[Topic, List[Tuple[Timestamp, Index]]] = {}

    # ============================================================ topics
    def register_topic(self, topic: Topic) -> None:
        with self._lock:
            if topic in self.buses:
                return                          # idempotent
            self.buses[topic] = []
            self.subscriptions[topic] = set()
            self.subscriber_indexes[topic] = {}
            self.event_index[topic] = {}
            self.timestamp_index[topic] = []

    def _check(self, topic: Topic) -> None:
        if topic not in self.buses:
            raise TopicNotFoundException(topic.name)

    # ========================================================= publisher
    def publish(self, topic: Topic, event: Event) -> "Future[None]":
        self._check(topic)
        return self.executor.submit(topic, lambda: self._add_event_to_bus(topic, event))

    def _add_event_to_bus(self, topic: Topic, event: Event) -> None:
        """Runs on the TOPIC's thread: publishes to one topic are serialised."""
        if event.id in self.event_index[topic]:
            return                              # idempotency: already have it
        current = Index(len(self.buses[topic]))
        self.timestamp_index[topic].append((event.timestamp, current))
        self.event_index[topic][event.id] = current
        self.buses[topic].append(event)
        for subscription in list(self.subscriptions[topic]):
            if subscription.type is SubscriptionType.PUSH:
                self._push(event, subscription)

    # ======================================================== subscriber
    def subscribe(self, subscription: Subscription) -> "Future[None]":
        """New subscribers start AFTER the events already published
        (use set_index_after_* to replay older ones)."""
        topic = subscription.topic
        self._check(topic)

        def register() -> None:
            # Runs on the topic thread, so the start index is consistent
            # with every publish queued before this subscribe.
            self.subscriptions[topic].add(subscription)
            self.subscriber_indexes[topic][subscription.subscriber_id] = Index(len(self.buses[topic]))

        future = self.executor.submit(topic, register)
        future.result()                         # FIX 2: done before we return
        return future

    def poll(self, topic: Topic, subscriber: EntityID) -> "Future[Optional[Event]]":
        """Next event for a PULL subscriber, or None if it is up to date."""
        self._check(topic)

        def next_event() -> Optional[Event]:
            subscription = self._subscription(topic, subscriber)
            index = self.subscriber_indexes[topic][subscriber]
            bus = self.buses[topic]
            while index.val < len(bus):
                event = bus[index.val]
                index = index.increment()
                if subscription is None or subscription.precondition(event):   # FIX 3
                    self.subscriber_indexes[topic][subscriber] = index
                    return event
            self.subscriber_indexes[topic][subscriber] = index
            return None

        return self.executor.get((topic, subscriber), next_event)

    def _push(self, event: Event, subscription: Subscription) -> None:
        if not subscription.precondition(event):                               # FIX 3
            return

        def deliver() -> None:
            try:
                self.retry_algorithm.attempt(subscription.handler, event)
            except RetryLimitExceededException as e:
                self._dead_letter(subscription.topic, event, e)
            except Exception as e:              # permanent failure: no retry
                self._dead_letter(subscription.topic, event, e)

        self.executor.submit((subscription.topic, subscription.subscriber_id), deliver)

    def _dead_letter(self, topic: Topic, event: Event, error: BaseException) -> None:
        if self.dead_letter_queue is None:
            log.error("dropping event %s on %s: %r", event.id, topic.name, error)
            return
        self.dead_letter_queue.register_topic(topic)
        self.dead_letter_queue.publish(topic, FailureEvent.of(event, error, self.timer.get_time()))

    def _subscription(self, topic: Topic, subscriber: EntityID) -> Optional[Subscription]:
        for s in self.subscriptions[topic]:
            if s.subscriber_id == subscriber:
                return s
        return None

    # ============================================================ replay
    def set_index_after_timestamp(self, topic: Topic, subscriber: EntityID,
                                  timestamp: Timestamp) -> "Future[None]":
        """Next poll returns the first event with timestamp > `timestamp`. O(log n)."""
        def move() -> None:
            entries = self.timestamp_index[topic]
            pos = bisect.bisect_right(entries, timestamp, key=lambda e: e[0])
            index = entries[pos][1] if pos < len(entries) else Index(len(self.buses[topic]))
            self.subscriber_indexes[topic][subscriber] = index
        return self.executor.submit((topic, subscriber), move)

    def set_index_after_event(self, topic: Topic, subscriber: EntityID,
                              event_id: EventID) -> "Future[None]":
        """Next poll returns the event after `event_id`. O(1)."""
        def move() -> None:
            index = self.event_index[topic].get(event_id)
            if index is None:
                raise EventNotFoundException(event_id.id)
            self.subscriber_indexes[topic][subscriber] = index.increment()
        return self.executor.submit((topic, subscriber), move)

    def get_event(self, topic: Topic, event_id: EventID) -> "Future[Event]":
        """Read any event by id (debugging/auditing). Doesn't move indexes."""
        def find() -> Event:
            index = self.event_index[topic].get(event_id)
            if index is None:
                raise EventNotFoundException(event_id.id)
            return self.buses[topic][index.val]
        return self.executor.get(topic, find)

    def close(self) -> None:
        self.executor.shutdown()
