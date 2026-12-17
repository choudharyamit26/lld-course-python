# LLD cheat sheet

## The yardstick

| | Question |
|---|---|
| **Correctness** (check first) | Does it work? Run it, test it. |
| **Readability** | Can a teammate understand it quickly? Good names, no deep nesting, no magic numbers. |
| **Extensibility** | Can a slightly different requirement be added without rewriting existing code? |

## How the series designs

1. Clarify requirements; list behaviours with **CRUD**; list guarantees per operation.
2. Spend effort on the **core** (algorithmic or concurrent), not on plain CRUD.
3. Objects come from the **APIs** (game engine) or the **state** (Splitwise). Name them well.
4. **Class diagram before code** — cheaper to change.
5. A **sensible** algorithm is enough.
6. **Concurrency as its own step.**
7. **Mock** what isn't the point.
8. **Test on a worked example**; inject time.

## Principles — found from problems, then named

| Principle | One line | Where |
|---|---|---|
| **DRY** | put duplicates side by side, list the differences, pass them in; don't over-extract ("overfitting") | P1 ch 4 |
| **S**ingle Responsibility | a class has what it needs and nothing irrelevant; necessary, not sufficient | P1 ch 2 |
| **O**pen-Closed | add behaviour by adding (rules in a list, new classes), not by editing | P1 ch 5 |
| **L**iskov Substitution | subclasses honour every promise of the parent; no `NotImplementedError` overrides, no unchecked casts | P1 ch 6, 11 |
| **I**nterface Segregation | split interfaces by capability (`Board` vs `CellBoard`) | P1 ch 7 |
| **D**ependency Inversion | depend on abstractions; "the way you implement open-closed" | P1 ch 7, P2 rate limiter |
| Composition over inheritance | is-a → inheritance; has-a → composition; behaviour varying with state/config → composition | P1 ch 6, 11 |

## Patterns — use only when the situation shows up

| Situation | Pattern | Where |
|---|---|---|
| Many optional fields; constructors doubling | **Builder** (not for a single argument!) | P1 ch 5, P2 cache |
| Creation needs decisions / many implied params | **Factory** | P1 ch 9, 10 |
| Input picks the algorithm | **Strategy** (+ StrategyFactory) | P1 ch 10, P2 rate limiter |
| Few states, clear transitions | **State** — not for a total mesh | P1 ch 9 (rejected) |
| Independent rules | **Rule engine** | P1 ch 5, P3 coupons |
| Ordered steps tried until one applies | **Chain of Responsibility** | P1 ch 7 |
| Explore without changing the real object | **Prototype** (watch shallow copies) | P1 ch 3 |
| Undo / history | **Memento** (store state, don't reverse moves) | P1 ch 8 |
| Heavy object, create late | **Proxy** | P1 ch 8 |
| Many identical immutable objects | **Flyweight** / **Object pool** | P1 ch 8, 10 |
| Wide signatures; one change ripples everywhere | **Command** | P1 ch 11 |
| Many consumers of one event | **Publisher/Subscriber**, **Observer** | P1 ch 11, P2 event bus, P3 trading |
| Exactly one instance | **Singleton** — from the language/library, not hand-rolled | P1 ch 7 |
| Walk a collection | **Iterator** (if it fits — traversal functions sometimes read better) | P1 ch 4 |

## Concurrency toolkit

| Tool | Use when | Where |
|---|---|---|
| **Immutability** + reference swap | readers must never see half an update; stale is OK | P2 Splitwise |
| **Thread per key** (keyed executor) | per-key ordering, parallel across keys; finest key that keeps the guarantee | P2 cache, event bus |
| **Futures** | slow I/O must not block request threads | P2 all |
| **Request collapsing** | many readers of one missing key | P2 cache |
| **Causal ordering** | order only dependent tasks; timestamps across machines lie | P2 event bus |
| **Readers-writer lock** | frequent reads, rare writes | P3 orchestration |
| **Synchronous fast check** | the decision itself must be cheap | P2 rate limiter |

## Testing habits

* Automated asserts, not prints. Name suites by **behaviour**.
* One unit per test (a test that catches bugs in two classes isn't a unit test).
* Inject time. Deterministic tests.
* Don't trust green tests; never bend a test to fit the code.
* Fix in layers: nulls → interactions → concurrency.

## Red flags

God class/function · all classes in one file · nested maps ("a composite object is hiding") · 4–5 nested loops · deep nested ifs · if/else that grows every change · magic numbers · raw data exposed instead of APIs · no validation at entry points · casting on the fly · bare `Exception` · inheritance by instinct · single-argument builder · clever micro-optimisations · over-engineering.
