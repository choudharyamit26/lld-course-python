# Chapter 2 — Single Responsibility Principle (SRP)


## 1. The principle

**S** in SOLID. A piece of code should do **one thing** and do it well (like small composable Unix tools). This series' working definition:

> One class contains all relevant information for itself to function, and at the same time it does not take irrelevant or extra functionalities.

SRP is **necessary, not sufficient** — moving code to the right class does not make the code inside it good (our rule engine is still full of duplication; that is chapter 4).

## 2. What changed from chapter 1

| Before (ch 1) | After (ch 2) | Why |
|---|---|---|
| `GameEngine` did start, move, is_complete, suggest_move | `GameEngine` = start + move | "What makes the game run?" |
| `is_complete()` inside `GameEngine` | `RuleEngine.get_state()` | Rules are "universal truths" of the game — not AI, not moving. |
| `suggest_move()` inside `GameEngine` | `AIEngine.suggest_move()` | Intelligence is its own responsibility. |
| `move(board, player, move)` | `move(board, Move(cell, player))` | Data lives with the object it describes. |
| `GameResult` | `GameState` | Better name for what the rule engine returns. |
| `Board` = empty class | `Board(ABC)` with abstract `move()` | Every game has moves, but each game defines them. |
| one `models.py` | one module per object | A change to one model doesn't touch the others. |
| `isinstance` in `GameEngine.move` | `board.move(move)` | Polymorphism: the board knows how to move. |

### Where should "is the game over?" live? (this chapter's reasoning)

* Not the **GameEngine** — it starts and runs games.
* Not the **AI** — the AI *suggests* moves; it doesn't define legality.
* → a **RuleEngine**: what moves are legal, when the game ended, who won.

## 3. Code tour

```
gameengine/
├── api/
│   ├── game_engine.py   # start, move
│   ├── rule_engine.py   # get_state(board) -> GameState
│   └── ai_engine.py     # suggest_move(player, board) -> Move
├── game/                # board.py (ABC), cell.py, move.py, player.py, game_state.py
└── boards/tic_tac_toe_board.py
tests/test_game_play.py  # behaviour-named test suite
```

## 4. Testing habits from this chapter

* Unit tests fit here: a small monolith with no external systems to mock.
* Name suites after **behaviour** (`GamePlayTest`), not after classes (`GameEngineTest`).
* Shared setup goes into `setUp()`.
* Replace `input()` with a scripted move list; replace `print` with `assert`.
* Run tests one at a time while writing them — that way an index bug shows up immediately, before more code is built on top of it.
* Extract duplicated test code into a helper (`play_game`).

Trade-off this series admits: unit tests change when algorithms change, but the return is still higher than manual testing.

## 5. Python notes

* Java `abstract class` → `abc.ABC` + `@abstractmethod`. Instantiating an incomplete subclass raises `TypeError`.
* Java getters → plain attributes / frozen `@dataclass` (immutable value objects).

## 6. Run it

```bash
python -m unittest -v
python main.py --demo
```

## 7. Try it yourself

* `RuleEngine` and `AIEngine` both still say `isinstance(board, TicTacToeBoard)`. What would adding chess cost? (Chapter 7's Dependency Inversion answers this.)
