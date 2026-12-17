# Chapter 7 — Interface Segregation, Dependency Inversion, Chain of Responsibility, Singleton, Null Object


## 1. Multiple AI personalities

* **Fast AI** — first empty cell (`get_basic_move`).
* **Smart AI** — the optimal tic-tac-toe strategy (`get_optimal_move`):

1. **Offensive** — win now.
2. **Defensive** — block the opponent's immediate win.
3. **Fork** — play a cell that creates two threats.
4. **Center**.
5. **Corner**.
6. otherwise any move.

The first version was one long `if/else` with loose variables (`has_fork`, `fork_cell`, `fork_player`) "being set all the time".

## 2. Extract variables that travel together → `Fork`

Three values that always change together become one object: `Fork(player, cell)`; `None` = no fork. `GameInfo.has_fork` survives as a derived property, so old callers keep working.

## 3. Chain of Responsibility

Each tactic is a **`Placement`** object: it either handles the request or passes it on.

```python
class Placement(ABC):
    def place(self, board, player) -> Optional[Cell]: ...   # handle or None
    def next(self) -> Optional[Placement]: ...              # the next link

placement = OffensivePlacement.get()
while placement:
    cell = placement.place(board, player)
    if cell: return Move(cell, player)
    placement = placement.next()
```

Use it for **ordered steps, tried until one applies**. (Compare with the rule engine in ch 5: *independent* rules where order doesn't matter much.)

## 4. Singleton

Placements are stateless, so one object of each is enough: `OffensivePlacement.get()` always returns the same instance.

> Avoid hand-rolling singletons; use a library, a DI container or a language feature (in Python, a module-level instance).

| Python option | Notes |
|---|---|
| module-level instance | modules are imported once ⇒ natural singleton |
| `@functools.cache` on a factory (used here) | lazy, one instance, no locking code |
| hand-written `if _instance is None: _instance = X()` | ✗ not thread-safe (two threads can both see `None`) |

Singletons are fine for stateless objects; shared *mutable* singletons need concurrency care.

## 5. Null Object idea

`place()` returns `Optional[Cell]`: "couldn't place here" is a normal outcome, expressed in the type instead of an exception. The last link returns `None` from `next()`.

## 6. Utils

Offensive and Defensive had the same "try each empty cell on a copy" code → `utils/board_utils.find_winning_cell()`, also used by the rule engine.

## 7. Interface Segregation Principle (the **I**)

Chapter 6 refused `get_symbol()` on `Board` because *some future board might not have cells*. That turns out to be a weak argument — a sign of over-engineering, designing for hypothetical boards. Meanwhile the rules couldn't use cells cleanly.

Better: **split the interface by capability.**

```
Board       move(), copy(), get_rules()                   ← every board
 └─ CellBoard  + get_symbol(), empty_cells(), move_count()  ← boards made of cells
      └─ TicTacToeBoard
```

> Some responsibilities belong to particular kinds of classes; generic responsibilities belong to all of them. Split interfaces accordingly.

This series also notes ISP is a good lens for **splitting a large microservice**.

## 8. Dependency Inversion Principle (the **D**)

> Don't depend on concrete classes; invert the dependency so code depends on a higher-level abstraction.

* `AIEngine`, placements, utils and `get_info` depend on **`CellBoard`**, not `TicTacToeBoard`.
* `AIEngine` depends on the **`Placement`** abstraction (only the chain head).
* Placements receive `get_state` / `find_fork` as injected functions (`placements.configure`) instead of importing `RuleEngine`.

> Dependency inversion is how you achieve open-closed in practice.

**L, I, D together** are small rules to follow whenever you use inheritance: subclasses honour the parent (L), interfaces are split by capability (I), code depends on abstractions (D).

## 9. Code tour

```
gameengine/
├── game/board.py            # Board + CellBoard (ISP)
├── game/fork.py             # Fork value object
├── placements/placement.py  # Placement ABC (chain link)
├── placements/tactics.py    # 5 singleton tactics + configure()
├── utils/board_utils.py     # find_winning_cell, can_win_in_one
└── api/ai_engine.py         # fast vs smart personalities
tests/test_placements.py     # chain order, singletons, ISP, AI vs AI = draw
```

```bash
python -m unittest -v
python main.py
```
