# Chapter 1 — Building a game engine (no design yet)


## 1. What is Low Level Design?

Low level design (LLD) is about how you write the **classes, functions and their relationships** inside one service. This series judges code on three things:

| Factor | Question to ask | Why it matters |
|---|---|---|
| **Readability** | Can another engineer understand this quickly? | Unreadable code makes every bug fix and change expensive. |
| **Extensibility** | If the requirement changes slightly, can I add the feature *without* big rewrites? | Requirements always change. |
| **Correctness** | Does it actually work? | Bugs in production cost money and reputation. Check this *first*. |

The series is split into **guiding principles** (DRY, SOLID, composition vs inheritance) and **design patterns** ("blueprints for thinking" — most daily problems have been solved before).

## 2. The project

A product manager asks for a **turn-based game AI engine**: start a game, make moves, know when it is over and who won, and let the computer play. We use tic-tac-toe as the concrete example.

## 3. How this series starts: API first, objects fall out

The first thing written is the **public API**, not the classes:

```python
start(game_type)            -> Board
move(board, player, move)   -> None
is_complete(board)          -> GameResult
suggest_move(player, board) -> Move
```

Writing the signatures forces the objects into existence: `Board`, `Player`, `Move`, `GameResult`, `Cell`.

**Why `GameResult` and not `bool`?** A boolean only says "over / not over". You also need *who won* or *draw*, so you need an object.

## 4. Code tour

```
ch01_building_a_game_engine/
├── gameengine/
│   ├── api/game_engine.py          # ONE class doing everything (on purpose)
│   ├── game/models.py              # ALL models in ONE file (on purpose)
│   └── boards/tic_tac_toe_board.py # 3x3 grid, get_cell / set_cell
├── main.py                         # human vs computer loop
└── tests/test_game_engine.py       # correctness checks
```

* `GameEngine.is_complete()` — four nearly identical loops (rows, columns, diagonal, reverse diagonal) plus a draw check.
* `GameEngine.suggest_move()` — the "AI": first empty cell.
* `TicTacToeBoard.get_cell()` lives on the **concrete** board, not on `Board`, because not every game has cells (*Parent vs. Base class functions*).

## 5. The debugging story

The first version checked `first character of the row == every other character`. On an **empty** row all three cells are `None`, so they are "equal" and the game ended at once. The fix is a **null check** (`first is not None`). Also added: `set_cell` refuses to overwrite a taken cell — validate at entry points.

## 6. What is wrong with this code? (the whole series fixes these)

| Smell | Where | Fixed in |
|---|---|---|
| One class has many responsibilities (rules + AI + moves) | `GameEngine` | ch 2 — SRP |
| Same loop copy-pasted 4 times | `is_complete` | ch 4 — DRY |
| Every new rule edits `is_complete` | `is_complete` | ch 5 — Open-Closed |
| All models in one file, tight coupling | `models.py` | ch 2 — packages |
| `isinstance(board, TicTacToeBoard)` everywhere | `GameEngine` | ch 7 — DIP |
| Magic number `9` | draw check | ch 4 |
| `Move` doesn't know its player | `Move` | ch 2 |

## 7. Run it

```bash
cd part1_game_engine/ch01_building_a_game_engine
python -m unittest -v        # tests
python main.py               # play against the computer
python main.py --demo        # computer vs computer
```

## 8. Try it yourself

1. Add a 4x4 tic-tac-toe. Count how many places you must edit. (That count is the "extensibility" score of this code.)
2. Make the AI block an obvious win. Where would that code go? Does it feel right inside `GameEngine`?
