# Chapter 4 — Don't Repeat Yourself (DRY) and the Iterator pattern


## 1. The principle

Every piece of knowledge should live in **one** place. When the same logic is copied, a bug fix or rule change must be made in every copy — and one copy always gets forgotten.

## 2. This series' DRY recipe

1. **Put the duplicated blocks side by side.**
2. **List the small differences.**
3. **Pass the differences in** as parameters or functions, and write the common logic once.

Applied to `get_state()`:

| Block | j-th symbol of line i |
|---|---|
| rows | `get_symbol(i, j)` |
| columns | `get_symbol(j, i)` |
| diagonal | `get_symbol(j, j)` |
| reverse diagonal | `get_symbol(j, n-1-j)` |

Only the **traversal** differs. So:

```python
def find_streak(traversal, lines, length) -> GameState:
    for i in range(lines):
        start_of_streak = traversal(i, 0)
        possible_streak = start_of_streak is not None
        ...
```

and the caller passes lambdas (Java: `BiFunction<Integer,Integer,String>`). Note the renames this series makes on the way: `first character` → **`start_of_streak`**, flag → **`possible_streak`**. Naming is half of readability.

## 3. Iterator design pattern — and why this series didn't keep it here

An **iterator** walks a collection one element at a time (`has_next()/next()` in Java, `__next__` / generators in Python) without exposing how the collection is stored.

This series tries replacing the traversal function with a cell iterator, then reverts:

* The iterator only says *"next cell"*. The caller still has to remember the first symbol and compare.
* The traversal function answers *"symbol at (line i, position j)"* directly — two indexes at once.

→ **Use the tool that fits the problem.** In this code:

* `RuleEngine.find_streak` uses a **traversal function** (compare along a line).
* `TicTacToeBoard.empty_cells()` is an **iterator** (the AI just needs "the next empty cell"), and it removed the duplicated double loop from two AI methods.
* `RuleEngine.cells_of_line()` shows the iterator alternative for comparison.

## 4. Don't over-extract

> Over-extracting is like overfitting in machine learning: the code becomes rigid and fits only today's cases.

Extracting every tiny similarity into a generic helper creates code that is hard to read and breaks when one caller needs something slightly different. Extract what is truly the same.

This series also recommends just **trying refactors locally** (even without committing) instead of over-planning on paper.

## 5. Other clean-ups in this chapter

* `SIZE = 3` replaces magic numbers `3` and `9`.
* `get_cell()` → `get_symbol()` (it returns a symbol).
* AI: offence and defence call the same finder with a different player.

## 6. Safety net

`tests/test_rule_engine.py` pins every branch of `get_state()` before the refactor. Same tests green after the refactor ⇒ behaviour unchanged.

```bash
python -m unittest -v
```

## 7. Try it yourself

* Make `SIZE = 4`. Does everything still work? (It should — that's the payoff.)
* Rewrite `find_streak` using only `cells_of_line()`. Which version reads better?
