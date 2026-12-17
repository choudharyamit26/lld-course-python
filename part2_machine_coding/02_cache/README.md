# Machine coding 2 — A cache


## 1. What is a cache?

A cache stores part of a database **in memory** so reads are fast — a small mirror image of a database.

## 2. Requirements via the CRUD model

| Operation | In a cache |
|---|---|
| **Read** | `get(key)` |
| **Create / Update** | `set(key, value)` with a **write policy** |
| **Delete** | never by clients — the cache deletes on **expiry** (data too old) or **replacement** (full; drop the least useful entry) |

### Write policies

| | Write-through | Write-back |
|---|---|---|
| How | update the DB **synchronously**, then the cache | update the cache, persist **later** (async / bulk) |
| Pro | consistent; other caches see new data in the DB | fewer DB writes, faster |
| Con | slower writes | data lost if the cache dies before flushing; other caches stale |

Write-through is a good default, but the right choice depends on the situation.

### Ordering guarantee: read your own writes

If a client's write was acknowledged, its later reads must see it. So reads/writes for a key that arrive after a pending write wait for it. (Stronger guarantees — every cache always consistent via DB notifications — are possible but not required.)

### Full requirement list

1. Eviction: **LRU** or **LFU**
2. Write policies: write-through / write-back
3. **Request collapsing** — many requests for the same missing key → one DB call
4. **Hot loading** — prefetch keys on start-up
5. **Events** on load / update / eviction → log or message queue (analytics)
6. **Expiry**
7. Read your own writes, without blocking request threads

## 3. Design decisions

### 3.1 Asynchronous API 

A server has a few threads reading sockets. If `get()` blocks them on the database, other clients wait (**head-of-line blocking**). So `get/set` return a **Future** immediately (`concurrent.futures.Future` here; Java's `CompletableFuture` in this series).

### 3.2 Thread per key 

```
executor = executors[hash(key) % pool_size]   # each one is single-threaded
```

All operations on one key run **in order** on one thread ⇒ read-your-writes for free; different keys still run in parallel. Both data locality and sequential execution are necessary. With multiple cores, if a key's write and read landed on different threads they could run in either order — see `threads_on_multiple_cores.png`. Locks are the alternative, but a lock holder can stall or die holding the lock.

![thread assignment](thread_assignment.png)

### 3.3 Two indexes for fast eviction (Code #2)

* **Expiry queue** ordered by **load time**.
* **Priority queue** ordered by `AccessDetails`: LRU → last access; **LFU → access count, ties broken by LRU**.

With several ordering parameters, a simple sorted map is not enough. `AccessDetails` is immutable and separate from `Record` so it can be a sort key.

Python note: `heapq` can't update or remove from the middle, so we use **lazy deletion** — push a fresh entry on every change, and skip stale entries when popping.

### 3.4 Eviction order (Code #3)

When full: **first remove expired records**, then — only if still full — evict by priority. A record found expired on `get()` is reloaded.

### 3.5 Request collapsing & hot loading (Code #4)

* Concurrent `get(k)` calls share one Future → one `load(k)`. A `set(k)` clears the shared Future so later reads queue behind the write.
* `keys_to_eagerly_load` are fetched at construction.

### 3.6 Builder

Many optional settings → `CacheBuilder` (see part 1, ch 5).

![sequence diagram](sequence_diagram.png)

## 4. Code tour

```
cache/
├── cache.py          # Cache: get/set, thread per key, indexes, eviction, collapsing
├── cache_builder.py  # CacheBuilder
├── data_source.py    # DataSource ABC + InMemoryDataSource mock (counts calls, can be slow)
├── timer.py          # Timer, SettableTimer (injected time)
└── models/           # Record, AccessDetails, EvictionAlgorithm, PersistAlgorithm, events
tests/test_cache.py   # one test per requirement
```

## 5. Run

```bash
python -m unittest -v
```

## 6. Things to discuss in an interview

* `hash(key) % n` with a hot key overloads one thread — consistent hashing or splitting hot keys.
* Write-back durability: a write-ahead log before acknowledging.
* Distributed caches: route each key to one cache node first (this series assumes this partitioning), then to one thread.
