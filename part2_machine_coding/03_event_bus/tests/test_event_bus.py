"""
Event bus tests.

The first two are direct ports of the original Java EventBusTest
(defaultBehavior, setIndexAfter). The rest cover the requirements and the
fixes listed in event_bus.py.

Habit: fix in layers - nulls first, then
interactions, then concurrency.
"""
import threading
import time
import unittest

from eventbus import EventBus
from eventbus.exceptions import EventNotFoundException, RetryableException
from eventbus.models import (EntityID, Event, EventID, FailureEvent, Subscription,
                             SubscriptionType, Timestamp, Topic)
from eventbus.retry import ExponentialBackOff, PeriodicRetry
from eventbus.utils import Timer

TOPIC_1 = Topic("topic-1")
SUB_1 = EntityID("subscriber-1")


def make_event(timer, event_id, **attrs):
    return Event(EventID(event_id), "event-name", attrs, timer.get_time())


def pull(topic=TOPIC_1, sub=SUB_1, precondition=lambda e: True):
    return Subscription(topic, sub, SubscriptionType.PULL, precondition)


class RuleEngineTests(unittest.TestCase):
    def setUp(self):
        self.timer = Timer()
        self.bus = EventBus(1, PeriodicRetry(5, 1000), None, self.timer)
        self.bus.register_topic(TOPIC_1)

    def tearDown(self):
        self.bus.close()

    def test_default_behavior(self):
        self.bus.publish(TOPIC_1, make_event(self.timer, "event-id-1"))
        self.bus.subscribe(pull())
        self.assertIsNone(self.bus.poll(TOPIC_1, SUB_1).result())   # joined after event 1
        self.bus.publish(TOPIC_1, make_event(self.timer, "event-id-2"))
        event2 = self.bus.poll(TOPIC_1, SUB_1).result()
        self.assertEqual(event2.id, EventID("event-id-2"))

    def test_set_index_after(self):
        e1 = make_event(self.timer, "event-id-1")
        for e in [e1] + [make_event(self.timer, f"event-id-{i}") for i in (2, 3, 4)]:
            self.bus.publish(TOPIC_1, e)
        self.bus.subscribe(pull())
        self.assertIsNone(self.bus.poll(TOPIC_1, SUB_1).result())

        self.bus.set_index_after_event(TOPIC_1, SUB_1, EventID("event-id-2"))
        self.assertEqual(self.bus.poll(TOPIC_1, SUB_1).result().id, EventID("event-id-3"))
        self.assertEqual(self.bus.poll(TOPIC_1, SUB_1).result().id, EventID("event-id-4"))
        self.assertIsNone(self.bus.poll(TOPIC_1, SUB_1).result())

        self.bus.set_index_after_timestamp(TOPIC_1, SUB_1, e1.timestamp)
        for expected in ("event-id-2", "event-id-3", "event-id-4"):
            self.assertEqual(self.bus.poll(TOPIC_1, SUB_1).result().id, EventID(expected))
        self.assertIsNone(self.bus.poll(TOPIC_1, SUB_1).result())


class RequirementTests(unittest.TestCase):
    def setUp(self):
        self.timer = Timer()
        self.dlq = EventBus(1, PeriodicRetry(0, 0), None, self.timer)
        self.slept = []
        self.bus = EventBus(4, PeriodicRetry(3, 10, sleep=self.slept.append), self.dlq, self.timer)
        self.bus.register_topic(TOPIC_1)

    def tearDown(self):
        self.bus.close()
        self.dlq.close()

    def test_push_subscriber_receives_events_in_order(self):
        received, done = [], threading.Event()

        def handler(event):
            received.append(event.id.id)
            if len(received) == 50:
                done.set()

        self.bus.subscribe(Subscription(TOPIC_1, SUB_1, SubscriptionType.PUSH, handler=handler))
        for i in range(50):
            self.bus.publish(TOPIC_1, make_event(self.timer, str(i)))
        self.assertTrue(done.wait(5))
        self.assertEqual(received, [str(i) for i in range(50)])

    def test_retry_then_success(self):
        calls, done = [], threading.Event()

        def flaky(event):
            calls.append(event)
            if len(calls) < 3:
                raise RetryableException("timeout")
            done.set()

        self.bus.subscribe(Subscription(TOPIC_1, SUB_1, SubscriptionType.PUSH, handler=flaky))
        self.bus.publish(TOPIC_1, make_event(self.timer, "e1"))
        self.assertTrue(done.wait(5))
        self.assertEqual(len(calls), 3)
        self.assertEqual(self.slept, [0.01, 0.01])            # slept BEFORE each retry

    def test_dead_letter_queue_after_retry_limit(self):
        def always_fails(event):
            raise RetryableException("down")

        self.bus.subscribe(Subscription(TOPIC_1, SUB_1, SubscriptionType.PUSH, handler=always_fails))
        self.bus.publish(TOPIC_1, make_event(self.timer, "e1"))
        self.dlq.register_topic(TOPIC_1)
        diagnoser = EntityID("diagnoser")
        self.dlq.subscribe(pull(sub=diagnoser))
        # Replay the DLQ from the beginning (the failure may already be there).
        self.dlq.set_index_after_timestamp(TOPIC_1, diagnoser, Timestamp(0))
        deadline = time.time() + 5
        failure = None
        while failure is None and time.time() < deadline:
            failure = self.dlq.poll(TOPIC_1, diagnoser).result()
            time.sleep(0.01)
        self.assertIsInstance(failure, FailureEvent)
        self.assertEqual(failure.original_id, EventID("e1"))
        self.assertEqual(len(self.slept), 3)                  # 3 retries, then gave up

    def test_idempotent_publish(self):
        self.bus.subscribe(pull())
        e = make_event(self.timer, "same-id")
        self.bus.publish(TOPIC_1, e)
        self.bus.publish(TOPIC_1, e).result()                 # retry from the publisher
        self.assertEqual(self.bus.poll(TOPIC_1, SUB_1).result().id, EventID("same-id"))
        self.assertIsNone(self.bus.poll(TOPIC_1, SUB_1).result())

    def test_precondition_filters_events(self):
        self.bus.subscribe(pull(precondition=lambda e: e.attributes.get("kind") == "profile"))
        self.bus.publish(TOPIC_1, make_event(self.timer, "1", kind="session"))
        self.bus.publish(TOPIC_1, make_event(self.timer, "2", kind="profile")).result()
        self.assertEqual(self.bus.poll(TOPIC_1, SUB_1).result().id, EventID("2"))

    def test_get_event_and_missing_event(self):
        self.bus.publish(TOPIC_1, make_event(self.timer, "x")).result()
        self.assertEqual(self.bus.get_event(TOPIC_1, EventID("x")).result().id, EventID("x"))
        with self.assertRaises(EventNotFoundException):
            self.bus.get_event(TOPIC_1, EventID("nope")).result()

    def test_events_are_immutable(self):
        e = make_event(self.timer, "x", a="1")
        with self.assertRaises(Exception):
            e.attributes["a"] = "2"

    def test_many_publishers_one_total_order(self):
        self.bus.subscribe(pull())

        def publisher(p):
            for i in range(100):
                self.bus.publish(TOPIC_1, make_event(self.timer, f"{p}-{i}"))

        threads = [threading.Thread(target=publisher, args=(p,)) for p in range(4)]
        for t in threads: t.start()
        for t in threads: t.join()
        self.bus.publish(TOPIC_1, make_event(self.timer, "last")).result()
        seen = []
        while (e := self.bus.poll(TOPIC_1, SUB_1).result()) is not None:
            seen.append(e.id.id)
        self.assertEqual(len(seen), 401)
        for p in range(4):                                    # each publisher's order kept
            mine = [s for s in seen if s.startswith(f"{p}-")]
            self.assertEqual(mine, [f"{p}-{i}" for i in range(100)])


class RetryAlgorithmTest(unittest.TestCase):
    def test_exponential_backoff_waits(self):
        waits, attempts = [], []

        def task(_):
            attempts.append(1)
            raise RetryableException()

        with self.assertRaises(Exception):
            ExponentialBackOff(4, sleep=waits.append).attempt(task, None)
        self.assertEqual(waits, [1, 2, 4, 8])
        self.assertEqual(len(attempts), 5)

    def test_non_retryable_fails_fast(self):
        waits = []
        with self.assertRaises(ValueError):
            PeriodicRetry(5, 100, sleep=waits.append).attempt(lambda _: int("x"), None)
        self.assertEqual(waits, [])


if __name__ == "__main__":
    unittest.main()
