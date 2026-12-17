# Machine coding 4 — A rate limiter (client library + server)


## 1. What is rate limiting?

Controlling how many requests a service accepts per unit of time, so it isn't overwhelmed. Standard algorithms: **sliding window**, **token bucket**, **leaky bucket**, **timer wheel**. This series builds a sliding window with **back pressure**.

## 2. Architecture: who decides, who remembers

* The rate limiter **service** is distributed (no single point of failure) and backed by a database of configs.
* But a decision must be **fast**: if the rate-limit check eats into the request's latency, it defeats its own purpose.
* → a **client library** inside each service keeps a snapshot of its config and decides **locally**.
* Why still have a server? **Propagation / a single source of truth.** Three instances each accepting 100/s don't know the service-wide total is 270. Clients send **batched heartbeats**; the server aggregates and answers with the global count.

> Keep the decision logic on the client and the shared state on the server.

If a client loses the server it falls back to a standard policy (accept all / reject all / last known config). Unknown keys **fail open** here, so the limiter can't take a service down.

## 3. Configuration model

`ServiceConfig(service, key, limit, time_unit)` — e.g. `("sms", "otp", 10, SECOND)`. Different services, different request types, different units. A shared `TimeUnit` enum guarantees client and server mean the same thing (no nanoseconds the server doesn't understand).

## 4. Class diagram first

> Changing a class diagram is much cheaper than changing real code.

```
ratelimiter/
├── common/            TimeUnit, ServiceConfig  (shared representation)
├── server/
│   ├── requests/      Request (abstract) → UpdateConfig / ReadConfig / Heartbeat
│   ├── responses/     Response (same id as its request) → ...
│   ├── controller/    RateLimiterController: the public APIs
│   └── dao/           DBConnector (mock DB), ConfigDAO, MetricsDAO (own thread pool)
└── client/
    ├── api/           RateLimiterClient
    └── algorithm/     RateLimitingAlgorithm → SlidingWindow, TokenBucket
```

**Inheritance for requests** — this series picks it deliberately: an update request **is a** request (is-a), it doesn't **have** one.

## 5. Server details

* **Never block the request-reading thread.** DB work runs on the DAO's own pool; the controller chains futures (`_then` ≈ `thenApply`, `_compose` ≈ `thenCompose`) and returns immediately.
* **DAO** — one place for data-access patterns, so several controllers can query the same tables differently.
* This series suggests **Thrift** (or similar) to define the contract and generate request/response code.

## 6. Client details

| Method | Thread | Why |
|---|---|---|
| `should_accept(key)` | caller's, **synchronous** | must be cheap; no I/O |
| `load_config(key)` | client I/O pool | network call |
| `on_accept / on_reject(key, cb)` | low-priority pool | the *caller* owns what the callback does (count in DB, dead-letter the request…) |
| `heartbeat()` | client I/O pool | batched counts → global total |

### Dependency inversion

A sliding window needs a `ServiceConfig`; getting one means calling the server. Calling it **inside the constructor** blocks the creator (or forces the constructor to juggle futures). So the client fetches the config first, on its own pool, and **injects** it: `SlidingWindow(config)`. The algorithm depends on "a config", not on how to fetch it. I/O methods still return Futures so the signature shows they're I/O.

## 7. Sliding window with back pressure

```
should_accept(now):
    drop timestamps ≤ now − time_unit          # clearing stale entries (deque, O(1))
    if count < threshold: record now; accept
    else: reject
on_reject → threshold −= 1   (≥ minimum)       # back pressure
on_accept → threshold += 0.5 (≤ configured limit)   # forward pressure
```

This series catches its own bug: `threshold += 1` on every accept lets the threshold grow without bound. Forward pressure must be gentler and **capped**. `tests/…::test_forward_pressure_is_capped` pins it.

`TokenBucket` is included to show the algorithms are plug-and-play (Strategy).

## 8. Run

```bash
python -m unittest -v
```
