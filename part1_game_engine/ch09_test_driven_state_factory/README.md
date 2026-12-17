# Chapter 9 — Test-driven changes: State (rejected), Factory


## 1. The AI's growing if/else

The AI now plays at three levels depending on the board:

```python
if moves < STARTING_MOVES:      return basic move     # opening
elif moves < MIDDLE_GAME_MOVES: return smart move     # win or block
else:                           return optimal move   # full placement chain
```

## 2. Trying the State pattern — and rejecting it

**State pattern:** an object's behaviour depends on its state; each state is a class that acts *and* knows the next state. Great for traffic lights, connections, order lifecycles: few states, clear transitions.

Applied here (`experiments/state_pattern_attempt.py`), the red flags appear immediately:

1. Each state's `next()` needs the **same** board/player conditions — the transition logic is now duplicated across four states instead of living in one place.
2. Transitions aren't a property of the state: from any state you can reach any other (undo!). 5 states → 20 transitions. When every state can reach every other (a full mesh), the State pattern doesn't help. `experiments/test_state_attempt.py` measures the full mesh.
3. The real state is the whole board — effectively infinite states.

> State is the wrong fit for this refactoring, so the attempt is abandoned.

**Takeaway: check a pattern's preconditions before applying it.** And: Strategy fits best when the input decides which algorithm to use → chapter 10.

## 3. Writing tests for timed games

`Game` had many fields, duplicated timing logic and wasn't used anywhere. So: **write a test around it first, then refactor.**

Both timing branches did the same thing — compare a *current time* with an *end time*:

| Limit | current time | end time |
|---|---|---|
| per move | time since last move | max time per move |
| per player | player's total time | max time per player |

→ one helper `_made_in_time(current, end)` and a list of `(current, limit)` pairs (which also allows both limits at once). On ternary vs if/else this series prefers whichever keeps the reader from having to hold loose ends in their head.

## 4. Factory pattern

Writing that test exposed the real pain: **six constructor parameters** to make one `Game`. Callers had to know everything, even things implied by the kind of game.

> A factory turns complex object creation into a simple call.

```python
GameFactory.create_game()                          # leisure game
GameFactory.create_game(max_time_per_move=3000)    # timed game
```

The factory **decides** `timed` itself: no limits → not timed.

### Factory vs Builder

| | Builder (ch 5) | Factory (ch 9) |
|---|---|---|
| Problem | many optional fields | creation needs decisions / business logic |
| Caller | sets fields one by one | passes a few meaningful inputs |

> A factory is chosen here because creation involves decisions, not because there are many parameters (that would call for a builder).

## 5. Code tour

* `gameengine/game/game.py` — de-duplicated timing.
* `gameengine/factories/game_factory.py` — `GameFactory`.
* `gameengine/api/ai_engine.py` — the three-level if/else.
* `experiments/` — the rejected State pattern + a test that measures the mesh.
* `tests/test_game_factory.py`.

```bash
python -m unittest -v
```
