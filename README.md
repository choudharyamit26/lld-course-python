# Low Level Design in Python

[![tests](https://github.com/choudharyamit26/lld-course-python/actions/workflows/tests.yml/badge.svg)](https://github.com/choudharyamit26/lld-course-python/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A hands-on, open-source guide to **object-oriented low level design (LLD)** in Python. Learn SOLID principles, design patterns and machine-coding interview problems by watching one codebase evolve — with runnable code, tests and a write-up for every step.

- **Read it online:** https://choudharyamit26.github.io/lld-course-python/
- **Zero dependencies** — standard library only (`unittest`, `concurrent.futures`, `heapq`, `decimal`, `abc`, `dataclasses`).
- **Runnable & tested** — 20 suites, 360 tests.
- **Learn by diffing** — each chapter is a complete snapshot, so you can see exactly what a principle changes.

## Quick start

```bash
git clone https://github.com/choudharyamit26/lld-course-python.git
cd lld-course-python
python run_all_tests.py                              # run everything
cd part1_game_engine/ch01_building_a_game_engine
python main.py                                       # play tic-tac-toe vs the AI
```

## What's inside

### [Part 1 — Game engine series](part1_game_engine/README.md): principles and patterns

One tic-tac-toe AI engine, refactored chapter by chapter as new requirements arrive.

| Ch | Topic |
|---|---|
| 1 | A first design: readability, extensibility, correctness |
| 2 | Single Responsibility; unit tests |
| 3 | Smarter AI; Prototype |
| 4 | DRY; Iterator |
| 5 | Open-Closed; rule engine; Builder |
| 6 | Liskov Substitution; timers via composition |
| 7 | Interface Segregation; Dependency Inversion; Chain of Responsibility; Singleton; Null Object |
| 8 | Memento; Proxy; Flyweight; untangling nested loops |
| 9 | Test-driven changes; State (tried and rejected); Factory |
| 10 | Strategy; Object pool; fixing bugs with tests |
| 11 | Command; composition vs inheritance; Publisher/Subscriber |

### [Part 2 — Machine coding](part2_machine_coding/README.md)

| Problem | Core ideas |
|---|---|
| [Splitwise](part2_machine_coding/01_splitwise/README.md) | two-heap settlement, immutability, `Decimal` |
| [Cache](part2_machine_coding/02_cache/README.md) | write policies, read-your-writes, LRU/LFU + expiry, request collapsing |
| [Event bus](part2_machine_coding/03_event_bus/README.md) | topics, push/pull, keyed ordering, retries, dead letter queue, replay |
| [Rate limiter](part2_machine_coding/04_rate_limiter/README.md) | client/server split, heartbeats, DAO, sliding window |

### [Part 3 — Practice problems](part3_live_classes/README.md)

Ordered logger, coupon rule engine, calendar with recurring events, orchestration service, stock trading (Observer), plus design notes on chess, live scores, Twitter and more.

### Reference

[CHEATSHEET.md](CHEATSHEET.md) — principles, when to use each pattern, concurrency toolkit, testing habits, red flags.

## Suggested study path

1. Skim [CHEATSHEET.md](CHEATSHEET.md) to see the destination.
2. Work through Part 1 in order: README → code (read the header comments) → tests → "Try it yourself".
3. For Part 2, read the requirements and design it yourself **before** opening the code.
4. Use Part 3 for interview practice.

## Notes for readers coming from Java

| Java | Python (here) |
|---|---|
| `abstract class`, `interface` | `abc.ABC` + `@abstractmethod` |
| `final` fields, immutable objects | `@dataclass(frozen=True)`, `MappingProxyType`, tuples |
| `static` members | class attributes, `@classmethod`, `@staticmethod` |
| `BiFunction`, `Function` | lambdas, `Callable` |
| `CompletableFuture` | `concurrent.futures.Future` |
| `Executors.newSingleThreadExecutor()` | `ThreadPoolExecutor(max_workers=1)` |
| `PriorityQueue` / `TreeMap` | `heapq` (lazy deletion) / `bisect` |
| `BigDecimal` | `decimal.Decimal` |
| JUnit | `unittest.TestCase` |
| Guice `@Singleton` | module-level instance / `functools.cache` |

## Website

The docs are also published as a searchable site built with [Astro Starlight](https://starlight.astro.build) (source in [`website/`](website/)).

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License & attribution

Released under the [MIT License](LICENSE). This is an independent educational project, not affiliated with or endorsed by any course provider; it contains no third-party course videos, PDFs or quiz text. Trademarks belong to their owners.
