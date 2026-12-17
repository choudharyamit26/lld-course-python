# Chapter 10 — Strategy pattern, object pools, and test-driven bug fixing


## 1. Ways to construct objects

| Technique | What it is | Where here |
|---|---|---|
| **Factory** | creation logic with decisions in one place | `GameFactory` (ch 9), `StrategyFactory` |
| **Object pool** | hand out shared, pre-made instances | `Cell.get_cell(r, c)` |
| **Static initialisation** | data/methods that belong to the class, one copy | the pool is a class attribute; `get_cell` a classmethod |

### Object pool (`game/cell.py`)

There are only 9 cells, yet every move created a new `Cell`. The pool returns the same instance for the same coordinates. Safe **only because `Cell` is immutable** — never pool objects callers can mutate. To be honest, a cell is a very light object — the pattern matters for genuinely expensive objects (connections, threads, buffers).

Python mapping: Java `static` field → class attribute; Java `static` method → `@classmethod` / `@staticmethod`.

## 2. Timed test cases → five bugs

Tests written around timed games failed, and debugging them uncovered (see comments in `game/game.py`, tests in `tests/test_timed_bugs.py`):

1. Moves accepted after the winner was set.
2. Board move and winner set twice through overlapping branches.
3. A winning move never set the winner.
4. A rule check could overwrite a timeout winner → *defensive programming*: only check when no winner yet.
5. **In the factory:** a missing limit became `0` instead of `None`, so untimed games timed out instantly.

The takeaway: one test caught bugs in **both** `Game` and `GameFactory` — so it wasn't a unit test. Test the factory first, then the game logic. Here the factory's `create_config` is tested on its own.

Never "fix" a failing test by bending it to fit the code — find out which side is wrong (this series found bugs in *both* the test logic and the factory).

## 3. Strategy pattern

After the Game Factory, this series asks: can the AI's move choice come from a factory too? Factories return **objects**, so the three methods become three classes behind one interface:

```python
class Strategy(ABC):
    def get_optimal_move(self, board, player) -> Move: ...

BasicStrategy    # first empty cell
SmartStrategy    # win → block → basic     (only it needs offence/defence)
OptimalStrategy  # placement chain (ch 7)
```

> A factory that picks an algorithm is the Strategy pattern's companion.

`StrategyFactory.create_strategy(board, player)` picks one from the **input** — the precondition chapter 9 identified. The `AIEngine` shrinks to:

```python
strategy = self.strategy_factory.create_strategy(board, player)
return strategy.get_optimal_move(board, player)
```

### Honest assessment (this series')

* `AIEngine` now follows open-closed: new strategies never touch it.
* `StrategyFactory` does **not** — the if/else moved there. It can feel like the problem was merely handed to someone else, but at least it now lives in a place meant for it.
* It is still a little ugly, but it is an improvement: the branching is now isolated in a factory.

Old `get_basic_move/get_smart_move/get_optimal_move` remain as thin wrappers so callers don't break.

## 4. Code tour

```
gameengine/
├── game/cell.py                 # object pool
├── game/game.py                 # winner + 4 bug fixes
├── factories/game_factory.py    # bug 5 fix, create_config
├── strategies/                  # Strategy, 3 strategies, StrategyFactory
└── api/ai_engine.py             # two-line suggest_move
tests/test_timed_bugs.py, tests/test_strategy.py
```

```bash
python -m unittest -v
```
