# Chapter 3 — Exploring moves for the AI (Prototype pattern)


## 1. The new requirement

The AI should play better: **win when it can, block when it must**.

## 2. Design decisions in this chapter

### 2.1 One public method, not two

Should callers pick `suggest_move()` or `suggest_smart_move()`? No. Almost every caller wants the best move the AI can make, so the engine keeps **one** public `suggest_move()` and decides internally:

```
suggest_move(player, board)
 ├─ few moves played  → get_basic_move()   (fast; the tree is too big & nobody can win yet)
 └─ otherwise         → get_smart_move()   (win → block → basic)
```

### 2.2 No magic numbers

The first draft said `if moves < 2`. A bare `2` is a magic number and oddly specific, so it became a named threshold, `STARTING_MOVES`.

### 2.3 How do we "try" a move without changing the game?

| Option | Pros | Cons |
|---|---|---|
| **undo()** on the real board | one object; history for free | unsafe with concurrent players/threads; some undos cascade (chess promotion, check) |
| **copy()** the board, play on the copy | each explorer owns its copy → concurrency-safe; simple | uses memory (revisited in ch 8) |

This series picks **copy**.

## 3. Prototype design pattern

> The object itself knows how to make a copy of itself.

```python
class Prototype(ABC):
    @abstractmethod
    def copy(self): ...

class Board(Prototype): ...            # every board can be copied
board_copy = board.copy()              # caller doesn't know the internals
```

Only the board knows which fields need deep copying, so the copy logic belongs inside it. This series also mentions calendars: an update to a recurring event splits it into instances — the object knows how to clone itself.

### The shallow-copy trap

```python
new.cells = self.cells                     # shares the grid  ✗
new.cells = list(self.cells)               # shares each row  ✗
new.cells = [row[:] for row in self.cells] # independent      ✓
```

`tests/test_game_play.py::PrototypeTest` proves the copy is deep. (`copy.deepcopy` also works but is slower and hides what you copy.)

## 4. Code tour

* `game/board.py` — `Prototype` ABC, `Board.copy()` abstract.
* `boards/tic_tac_toe_board.py` — deep `copy()`, `move_count()`.
* `api/ai_engine.py` — `suggest_move` → basic / smart; `_find_winning_cell()` tries each empty cell on a copy and asks the **RuleEngine** if it wins (the AI doesn't re-implement rules).

## 5. Run it

```bash
python -m unittest -v
python main.py
```

## 6. Try it yourself

* Implement `undo()` instead and write a test where two "threads" explore at once. Where does it break?
* What is the cost of copying a 19×19 Go board for each of 361 candidate moves?
