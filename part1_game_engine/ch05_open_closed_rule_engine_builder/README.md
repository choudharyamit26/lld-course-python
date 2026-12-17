# Chapter 5 — Open-Closed Principle, Rule Engine and Builder


## 1. The new requirement

The product manager: *report whenever there is a fork* — a position where one player will win no matter what the opponent plays.

### Where does fork detection belong?

* **AI engine?** No. AI says *which move to make*.
* **Rule engine.** Whether something *is objectively a fork* is a fact about the game.

But `get_state()` only returns over/winner — and stuffing forks into it would make it grow forever. So a new `get_info()` returns a richer `GameInfo`.

## 2. The principle

> **Open for extension, closed for modification.** The goal is to add new functionality with minimal changes to existing code.

The test: *how do you add or remove a rule from `get_state()` without changing `get_state()`?* → **pass the rules in as data.**

## 3. From function to rule engine

`get_state()` was already a rule engine in disguise: it checked 5 conditions in order. Listing them explicitly:

```python
rules = [Rule("row win", ...), Rule("column win", ...), Rule("diagonal win", ...),
         Rule("reverse diagonal win", ...), Rule("full board draw", ...)]

def get_state(board):
    for rule in rules:
        state = rule.check(board)
        if state.is_over:
            return state
    return GameState(False, None)
```

New rule → append to the list (`add_rule`). `get_state()` never changes. Rules could even come from a config file or database. Order matters only where the rules interact (a win on the last move must beat the draw rule, so "full board" stays last).

## 4. The onion problem → Builder pattern

First attempt: `GameInfo(game_state, has_fork, player)` — a wrapper around `GameState`. Every new requirement wraps again: the onion keeps getting thicker and the innermost object gets harder and harder to reach. So `GameInfo` copies the fields it needs (`is_over`, `winner`) instead of nesting.

Then optional fields arrive (`player` may be absent, then `number_of_moves`...). Keeping old callers working with constructors means **doubling the constructors for each optional field** (telescoping constructors).

**Builder pattern:**

```python
info = (GameInfoBuilder()
        .is_over(False).winner(None)
        .has_fork(True).player(Player("X"))
        .number_of_moves(5)
        .build())
```

* New field → adding a field only needs one new method on the builder. Old code still compiles: non-breaking, backward compatible.
* `build()` is the natural place for validation (a fork must name its player).

**Python note:** keyword arguments with defaults already solve telescoping constructors. Reach for a builder when construction has steps or validation — and recognise it in Java/Go codebases and interviews.

**Anti-pattern (from ch 11):** a builder with a single argument and a single way to build is pointless — use a constructor.

## 5. Fork detection algorithm

For each player P: for **every** opponent reply (played on a `copy()` of the board), check whether P can still win in one move. If yes for all replies → P has a fork. It uses Prototype (ch 3) and nested loops — five-level-deep nested-loop labyrinth that chapter 8 cleans up.

## 6. Code tour

* `game/rule.py` — `Rule(name, condition)`.
* `game/game_info.py` — `GameInfo` + `GameInfoBuilder`.
* `api/rule_engine.py` — `rule_map`, `add_rule`, `get_state`, `get_info`, `_find_fork`.
* `tests/test_open_closed.py` — fork, builder, and *extension without modification*.

```bash
python -m unittest -v
```

## 7. Smells left for later

* `rule_map` keyed by a string `"TicTacToe"` (this series admits strings are a poor key) → ch 6: the board declares its rules.
* `isinstance(board, TicTacToeBoard)` still in the engines → ch 7.
* `_find_fork` is deeply nested → ch 8.
