# Part 3 — Practice problems and design notes

This series' recorded live classes are long, open discussions (some over two hours) rather than finished code drops. This part gives you:

* **Runnable Python implementations** for five of the problems, written from the problem statements — each file starts with a header explaining the requirements and the design choices discussed in class.
* **Study notes** for the remaining classes and the interview topics.

> Honest note: this series ships no source code for these classes. The designs here follow what was discussed, but the code is my own Python rendering, not a port.

Run all of them:

```bash
for d in 0*/; do (cd "$d" && python -m unittest -q); done
```

---

## Implemented

### 01 · Google question: ordered logger (`01_logger/`)
*Logger Part 1 + Part 2: Concurrency and Locking*

`start(id, t)`, `end(id, t)`, `poll()` prints the **earliest-started** process once it has ended — logs come out in start order although processes finish in any order.

* Map `id → Process` for O(1) `end()`; a linked list would make `end()` O(n).
* **TreeMap vs heap:** `poll()` only needs the earliest → a min-heap suffices (O(1) peek).
* Memory: one slow early process holds every later finished process in memory.
* Time is passed in (testability).
* Concurrency: locking the whole object is correct but limits parallelism; lock only the shared ordering structures; give each task a **future** that completes when its line prints.

### 02 · Coupon rule engine for food delivery (`02_coupon_rule_engine/`)
*Nov 2023*

* Validity checks: min cart value, payment method, expiry, first order… each a **`Rule`** object (rule engine / strategy; open-closed).
* Scope: coupon for a **user**, a **restaurant** or the **platform**.
* **Indexing** by scope → only candidate coupons are evaluated per cart.
* **Single `apply` API** with clubbing rules; reasons shown for coupons that don't apply ("add Rs 30 more").
* Admin dashboard JSON → objects via a **`RuleFactory`**.

### 03 · Calendar event scheduling (`03_calendar/`)
*April 2023*

* **Normalise** users ↔ events into a `participants(user_id, event_id)` table.
* **Client-generated ids clash** across users → key by `(owner, client_id)` (or server ids).
* **Recurring events = blueprint + instances** computed on demand.
* A cron-like rule gives the n-th occurrence → **binary search** to jump to any date in O(log n).
* "This and following" edits **split the blueprint** in two; one notification per recurrence.

### 04 · Orchestration service (`04_orchestration/`)
*April 2023*

A request lists calls with dependencies. **Validate** (unknown services, missing deps, **cycles** via Kahn's topological sort) → **decode** into a plan → look up a **service registry** → **call** dependents when their inputs are ready, independents in parallel. Registry protected by a **readers-writer lock** (many readers, rare writers).

### 05 · Stock trading app like Zerodha (`05_stock_trading/`)
*May 2023*

Class diagram: user, order, **order types** (market, limit — strategy), stock, **portfolio**; prices from an exchange **feed**; order status updates via the **Observer** pattern (portfolio and UI observe orders; the exchange observes the price feed).

---

## Notes only

### Machine coding: Chess (84 min)
What an LLD round judges: **code quality, extensibility, testability — not scale**. Design by drawing first: pieces, board, valid moves per piece, captures, check. Typical structure: `Piece` subclasses each know their move rules (polymorphism); `Board` holds positions; a `Game`/`RuleEngine` validates turn, check and checkmate — compare with part 1's game engine (rule engine, `copy()` to test whether a move leaves your king in check).

### June 2023: Live score updates, polling and WebSockets (106 min)
Open Q&A: interview rounds; **standardising code across a company**; a **counter with many readers and writers** (locks, atomics, sharded counters). Main design: pushing live cricket scores — **short polling** (simple, wasteful), **long polling** (server holds the request until data changes), **WebSockets** (persistent, server push); **connection limits** per machine (file descriptors, memory) and scaling out with a pub/sub fan-out tier.

### July 2023: Twitter design with trending (82 min)
Users, tweets, comments, reactions — tweets and comments share a **common "commentable" abstraction**. A **timeline service**; avoid crashing on **fan-out** to millions of followers (fan-out on write for most users, on read for celebrities). A **trending list shared by everyone** (counts over a sliding window, top-K). Abstract class for shared behaviour.

### Oct 2023: Pub/Sub message queue design (88 min)
Topics and subscribers, **a pointer (offset) per subscriber**, **acknowledgements and retries**, **push vs pull** and **back pressure**; implement the queue API with an **abstraction over the topic data structure**. → Fully implemented in **Part 2 · Event bus**. Also: how to learn LLD and HLD.

### Dec 2023: Database schema design and Git storage (88 min)
Design a schema **from the API side** (what queries must be fast) and **from the data side** (entities and relations). **Access control lists**: rules for edit / comment / view; an **index** to answer "what can this user see". Git stores content by **hash**: blobs (file contents), trees (directories), commits (tree + parent + metadata) — identical content is stored once and history is a chain of hashes.

---

## Interview topics

* **Design Tic Tac Toe (15 min)** — requirements to code for tic-tac-toe in an interview. Part 1 of this repo is the long version of the same problem.
* **Zomato LLD interview with Keerti Purswani (43 min)**, **Mock LLD interview (48 min)**, **IRCTC system design (59 min)** — interview walkthroughs. Practise them with the playbook: clarify → find the core → objects → class diagram → APIs → algorithm → concurrency → tests.
