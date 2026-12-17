# Machine coding 3 — An event bus


## 1. What is an event bus?

A system where **publishers** post events and **subscribers** receive them, without knowing about each other. Events are partitioned by type into **topics** (e.g. `profile`, `session`). You subscribe to each topic you care about.

## 2. Requirements (CRUD model again)

| Area | Requirement |
|---|---|
| Create | publish to a topic; many publishers and subscribers; multiple topics |
| Read | **pull** (subscriber polls) or **push** (bus calls the subscriber) |
| Update / Delete | **never** — events are immutable; corrections are new events (financial systems love this) |
| Replay | move a subscriber to *after event X* or *after time T* (recovery after downtime, new services, debugging) |
| Reliability | **retries** with a pluggable algorithm, then a **dead letter queue** to diagnose later |
| Idempotency | the same event id published twice is processed once |
| **Ordering** | the hardest: credit-then-debit is fine, debit-then-credit is illegal |

### Why not order by timestamp?

Different machines' clocks drift and run at different speeds; a "4" on a fast machine may precede a "3" on a slow one. Network time protocols and **vector clocks** help, but this series chooses something simpler: order by acceptance position, using threads.

## 3. Mechanics: ordering with threads

* One thread → perfectly ordered but slow (a 20 s task blocks 1 s tasks).
* Many threads → fast but unordered.
* **Causal ordering:** order only the tasks that depend on each other.

**KeyedExecutor**: `executors[hash(key) % n]`, each single-threaded. Same key ⇒ same thread ⇒ same order.

| Operation | Key | Guarantee |
|---|---|---|
| publish, subscribe | `topic` | all writes to a topic totally ordered across publishers (**strong**) |
| poll, push, replay | `(topic, subscriber)` | reads ordered per subscriber per topic; everything else parallel (**weak**) |

`hash(subscriber)` alone would serialise a subscriber's unrelated topics; `(subscriber, topic)` is the finest key that keeps the guarantee.

## 4. Data structures

```
buses              Topic → [Event]                 append-only log
subscriptions      Topic → {Subscription}
subscriber_indexes Topic → {EntityID → Index}       where each subscriber reads next
event_index        Topic → {EventID → Index}        set_index_after_event   O(1)
timestamp_index    Topic → sorted [(Timestamp, Index)]  set_index_after_timestamp O(log n)
```

Only `subscriber_indexes` changes after publishing — the others never change, because events are immutable. (Java uses `ConcurrentSkipListMap.higherEntry`; Python uses `bisect` on an append-only sorted list.)

## 5. Wrapper classes

All maps were `str → str → int`. `Topic`, `EntityID`, `EventID`, `Timestamp`, `Index` (frozen dataclasses) make code **readable and type-safe** — a type checker catches passing a subscriber id as a topic.

## 6. Extensible retry algorithm

`RetryAlgorithm` owns the loop; subclasses supply only the wait function:

* `PeriodicRetry(n, wait)` — same wait each time.
* `ExponentialBackOff(n)` — 1 s, 2 s, 4 s, 8 s …

A handler raises `RetryableException` for transient failures; other exceptions fail fast. After the limit → `FailureEvent` into the **dead letter queue** (itself an `EventBus`).

## 7. Fixes over this series' Java (each has a test)

1. Retries slept *after* recursing instead of before each retry.
2. `subscribe()` (topic thread) could finish *after* a following `poll()` (subscriber thread) → now waits.
3. `precondition` was stored but never applied.
4. Idempotency was listed as a requirement but not implemented.

## 8. API

```python
bus = EventBus(threads=4, retry_algorithm=ExponentialBackOff(5), dead_letter_queue=dlq)
bus.register_topic(Topic("profile"))
bus.publish(topic, event)                       # Future
bus.subscribe(Subscription(topic, sub_id, SubscriptionType.PULL / PUSH, precondition, handler))
bus.poll(topic, sub_id).result()                # Event or None
bus.set_index_after_event(topic, sub_id, event_id)
bus.set_index_after_timestamp(topic, sub_id, timestamp)
bus.get_event(topic, event_id)                  # audit, doesn't move indexes
```

![LLD diagram](lld_diagram.png)

## 9. Run

```bash
python -m unittest -v
```
