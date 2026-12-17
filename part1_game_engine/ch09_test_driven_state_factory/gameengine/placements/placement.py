"""
Placement - one link in a CHAIN OF RESPONSIBILITY.

the optimal tic-tac-toe move is
an ordered list of tactics, tried until one applies:

    1. Offensive  - win now if you can
    2. Defensive  - block the opponent's immediate win
    3. Fork       - create a fork
    4. Center     - take the centre
    5. Corner     - take a corner
    (otherwise    - any move)

The first version was a long if/else inside AIEngine with loose variables.
Chain of responsibility turns each step into an object that either HANDLES
the request (returns a cell) or PASSES it to next():

    placement = OffensivePlacement.get()
    while placement is not None:
        cell = placement.place(board, player)
        if cell is not None: return cell
        placement = placement.next()

Adding a tactic = writing one class and linking it in. The AIEngine loop
never changes (Open-Closed).

NULL OBJECT idea:
place() returns Optional[Cell]. "could not place a move" is a normal
answer, so we express it in the type (None) instead of raising, and
callers are forced to handle it. The last link's next() returns None.

Placements depend on CellBoard (an abstraction) and receive the rule
engine's get_state as a function - Dependency Inversion.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Callable, Optional

from gameengine.game import Cell, CellBoard, GameState, Player

GetState = Callable[[CellBoard], GameState]


class Placement(ABC):
    @abstractmethod
    def place(self, board: CellBoard, player: Player) -> Optional[Cell]:
        """Return a cell if this tactic applies, else None."""

    @abstractmethod
    def next(self) -> Optional["Placement"]:
        """The next link in the chain (None = end of chain)."""
