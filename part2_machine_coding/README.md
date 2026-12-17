# Part 2 — Machine coding

Four problems taken from requirements to working, tested code. Each folder is independent.

| # | Folder | Core difficulty | Key ideas |
|---|---|---|---|
| 1 | `01_splitwise` | settle a group with few payments | state-first objects, two-heap greedy, immutability for concurrency, `Decimal` for money, caching |
| 2 | `02_cache` | fast eviction + ordering | CRUD requirements, write-through/back, read-your-writes, thread per key, LRU/LFU + expiry indexes, request collapsing, hot loading |
| 3 | `03_event_bus` | ordering at scale | topics, push/pull, keyed executor, causal ordering, retries + DLQ, replay indexes, wrapper classes |
| 4 | `04_rate_limiter` | fast decisions, shared truth | client/server split, heartbeats, DAO + thread pools, dependency inversion, sliding window with back pressure |

## The machine-coding playbook (common to all four)

1. **Clarify requirements** — list behaviours with the **CRUD** model; list guarantees per operation.
2. **Find the core** — the algorithmic or concurrent part. Spend your time there, not on CRUD.
3. **Objects** — from the state (Splitwise) or from the APIs; name them well; compose small objects.
4. **Class diagram before code** — cheaper to change.
5. **A sensible algorithm** beats a clever one.
6. **Concurrency as its own step** — immutability, thread per key, futures, causal ordering.
7. **Mock what isn't the point** (databases, user service).
8. **Test on a worked example**, with injected time.

## Run everything in this part

```bash
for d in 0*/; do (cd "$d" && python -m unittest -q); done
```
