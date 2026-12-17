# Chapter 8 — Memory and code optimisations: Memento, Proxy, Flyweight, and the Labyrinth


## 1. New requirement: history and undo

Every game records its history; players can undo moves.

## 2. Memento pattern

> Keep a list of snapshots of an object, one per update, so you can see — or restore — how it used to look.

```python
game.move(move, ts)   # → history.add(board)   (snapshot after each move)
game.undo()           # → board = history.undo()  (restore previous snapshot)
```

**Store state, don't reverse moves.** Reversing is fragile (chess promotions, checks cascade); restoring a snapshot is always correct.

**Stable public API:** the internals of history can change while its public API stays the same. We switch the storage below from full boards to strings, and `add/get/undo/len` never change.

**Who owns history?** If the board kept its own history *and* handed out clones, you'd get boards holding boards holding histories. Here `Game` owns one `History`; the board stays a pure position.

Caveat this series raises: a board-only history doesn't know *who* made each move or whether a player moved twice — it's deliberately generic.

## 3. Memory: storing whole boards is heavy

### Compact representation

`TicTacToeBoard.representation()` → `"X.O.X...."` (9 chars). `from_representation()` rebuilds a board. History stores strings.

### Proxy pattern (`game/board_proxy.py`)

> A proxy can be used exactly like the original object.

`BoardProxy` implements `CellBoard`, holds only the string, and **builds the real board lazily** on the first call that needs it. Typical real uses: DB connections, remote/heavy objects.

| | Proxy | Plain representation + constructor |
|---|---|---|
| Drop-in where a `Board` is expected | ✓ | ✗ (caller converts) |
| Must forward every method | ✗ effort | — |
| Stays light after use | ✗ (holds full board once loaded) | ✓ |

This series prefers the simpler representation for History: this ends up even cleaner than a full proxy.

### Flyweight

Many identical, immutable objects → share one instance. `History._pool` is a flyweight factory: identical positions (common openings across thousands of stored games) point to the **same** string object. Safe because strings are immutable.

## 4. The Labyrinth (five-level-deep loops)

> Five nested loops would not survive a real code review.

What this series changes in the fork finder:

1. **No hard-coded `"X"`/`"O"`** → a `Symbol` enum owned by the board; loop `for symbol in Symbol`.
2. Splitting loops into functions alone only makes it slightly easier to read. The real fix is **reuse**: "can I still win next move?" is exactly the offensive placement's `find_winning_cell`.
3. **Only empty cells** — with fresh eyes the old code moved onto occupied cells: a real bug hidden by nesting.
4. Return the fork cell directly; delete flag variables.

Now it reads like the definition:

```python
def _is_fork_cell(board, player, cell):
    after_mine = board.copy(); after_mine.move(Move(cell, player))
    if game_over(after_mine): return False
    return all(still_wins_after(after_mine, player, reply)
               for reply in after_mine.empty_cells())
```

**Considered and skipped:** giving `Cell` a symbol. A chess cell holds a piece, a chain-reaction cell holds orbs… it would need composition, but nothing needs it yet — so skip it. Don't build what you don't need.

## 5. Code tour

* `game/history.py` — Memento + flyweight pool.
* `game/board_proxy.py` — Proxy.
* `boards/tic_tac_toe_board.py` — `Symbol` enum, `representation()`, `from_representation()`.
* `game/game.py` — history + `undo()`.
* `api/rule_engine.py` — de-nested `find_fork`.
* `tests/test_memory.py`.

```bash
python -m unittest -v
```
