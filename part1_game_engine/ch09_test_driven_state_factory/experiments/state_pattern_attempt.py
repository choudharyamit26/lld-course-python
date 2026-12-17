"""
A REJECTED refactoring, kept so you can see why.

THE STATE PATTERN
An object changes behaviour when its internal state changes. Each state is a
class that (a) performs the behaviour for that state and (b) knows which
state comes NEXT. It shines for things like a traffic light, a TCP
connection or an order lifecycle: a few states, clear transitions.

THE ATTEMPT
The AI's if/else (opening / middle / late) looks like states. So:

    class AIState(ABC):
        def move(board, player) -> Move   # behaviour
        def next(board, player) -> AIState  # transition

THE RED FLAGS this series finds
1. A state cannot say where to go next without looking at the current player and board. Every state's next() needs
   the SAME big if/else that we wanted to remove - now copied into every
   state: the transition logic is duplicated in four states instead of living in one place.
2. The transitions are not a property of the state. Positions can be undone
   (ch 8!), so from any state you may jump to any other: with 5 states that is
   5 * 4 = 20 transitions. With a full mesh of transitions, the State pattern does not help.
3. The real "state" is the whole board - technically infinite states.

VERDICT: State is unsuited to this refactoring, so do not use it here.
Check a pattern's preconditions BEFORE applying it.

STRATEGY instead? It fits best when the input decides which algorithm to apply. Here the input (the board) does
define the level of play -> chapter 10 uses Strategy + a StrategyFactory.

Run `python -m unittest experiments.test_state_attempt` to see the duplication
measured.
"""
from abc import ABC, abstractmethod


class AIState(ABC):
    """Each state must decide its own successor - that's where it breaks."""

    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def next(self, move_count: int) -> "AIState": ...


# Look at the three next() methods: IDENTICAL logic, copied 3 times.
# That copy is exactly the if/else we were trying to remove.

class Opening(AIState):
    def name(self): return "opening"

    def next(self, move_count):
        if move_count < 2:
            return Opening()
        elif move_count < 4:
            return MiddleGame()
        return LateGame()


class MiddleGame(AIState):
    def name(self): return "middle"

    def next(self, move_count):
        if move_count < 2:          # reachable after an undo!
            return Opening()
        elif move_count < 4:
            return MiddleGame()
        return LateGame()


class LateGame(AIState):
    def name(self): return "late"

    def next(self, move_count):
        if move_count < 2:
            return Opening()
        elif move_count < 4:
            return MiddleGame()
        return LateGame()


STATES = [Opening, MiddleGame, LateGame]


def transitions() -> set:
    """All (from, to) pairs reachable when the move count can go up or down."""
    pairs = set()
    for state in STATES:
        for move_count in range(10):
            pairs.add((state().name(), state().next(move_count).name()))
    return pairs
