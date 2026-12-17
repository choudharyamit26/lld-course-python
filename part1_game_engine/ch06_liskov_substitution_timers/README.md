# Chapter 6 — Liskov Substitution Principle, timers and composition


## 1. The new requirement: timed games

Each player has a timer; when it runs out, they lose. Some games also cap the time per move. Untimed ("leisure") games must keep working.

## 2. Where does the timer configuration go?

| Candidate | Verdict |
|---|---|
| `Board` | ✗ The board is the *current position*. If time is infinite the board doesn't need time at all, and **the same board** must work for timed and untimed games. |
| `GameState` / `RuleEngine` | ✗ Rules say what can happen *on the board*, not how the game was set up. |
| `TimedGame(GameConfig)` / `LeisureGame(GameConfig)` subclasses | ✗ Behaviour changes with configuration → prefer **composition**. |
| **`Game` has a `GameConfig`** | ✓ |

> Rule of thumb: when a class's behaviour changes with its state or configuration, prefer composition.

**Inheritance** models *is-a*; **composition** models *has-a*. A timed game *has* a timed configuration.

## 3. Encapsulating the clock (`game/game.py`)

* Every move sends a **timestamp**: timed or not, the caller just sends the timestamp and the game decides whether it matters.
* `time_taken = timestamp - last_move_time`.
* Per-player time in **one collection keyed by player**, not `player1_timer`, `player2_timer` variables.
* **The board never hears about time.** We added a feature by adding a class that *uses* `Board`.
* Time is **passed in**, never read from the system clock → deterministic tests.

The nested `if`s inside `Game.move()` are kept on purpose: this series flags nested conditions as the place where bugs tend to creep in — chapter 10's tests hunt those bugs.

## 4. Extracting nested objects → `RuleSet`

`Dict[str, List[Rule[TicTacToeBoard]]]` is a red flag:

* deep nesting is hard to read and to access;
* it **hides meaning** — a list of rules is a *rule set*.

So it becomes a named `RuleSet` object (iterable, can grow behaviour later).

## 5. The Liskov Substitution Principle

> **L** in SOLID: *you should not have subclasses which do not extend all the behaviours of the parent class.*

Equivalently: code written against `Board` must work with **any** `Board` subclass, without surprises.

The temptation: put `get_symbol()` on the base `Board` so a generic rule engine can call it. But a chess board may not have a symbol per cell, and neither may a hexagonal board — those subclasses would have to raise `NotImplementedError`. Code holding a `Board` would then break depending on which board it got. ✗

The fix:

* `Board` promises only what every board can do: `move()`, `copy()`, **`get_rules()`**.
* `TicTacToeBoard` builds **its own** `RuleSet`, so its rules may call `get_symbol()` safely.
* `RuleEngine.get_state()` becomes fully generic: `for rule in board.get_rules()`.
* Bonus: the string-keyed `rule_map` disappears.

Classic LSP violations to watch for:

* overriding a method to `raise NotImplementedError` / `UnsupportedOperation`;
* adding a method to a base class because *one* implementation needs it;
* type-casting (`isinstance` + downcast) to reach subclass-only behaviour.

## 6. Code tour

* `game/game_config.py`, `game/game.py` — composition for timers.
* `game/rule.py` — `Rule`, `RuleSet`.
* `game/board.py` — `get_rules()` added; LSP reasoning in comments.
* `boards/tic_tac_toe_board.py` — owns its rules.
* `api/rule_engine.py` — generic `get_state`, `get_game_state(game)` for timeouts.
* `tests/test_timed_game.py`.

```bash
python -m unittest -v
```

## 7. Try it yourself

Write a `ConnectFourBoard` with its own `get_rules()`. Does `RuleEngine.get_state()` need any change? (It shouldn't.)
