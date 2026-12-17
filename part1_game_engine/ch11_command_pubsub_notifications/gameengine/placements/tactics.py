"""
The five tactics of the chain.

SINGLETONS
Every placement is stateless, so we need exactly ONE object of each:
OffensivePlacement.get() always returns the same instance, and the chain
links are those shared instances.

Advice: avoid hand-rolling singletons - use your language or a library.
In Python the idiomatic tools are:
  * a module-level instance (modules are imported once => singletons), or
  * functools.cache on a factory function, which is what `get()` uses.
Both are thread-safe enough for stateless objects and need no locking code.
(The hand-rolled "if instance is None: instance = X()" is NOT thread-safe:
two threads can both see None.)

The RuleEngine's get_state and fork finder are injected once via
configure() so the placements don't import the RuleEngine class (DIP; no
circular imports).
"""
from __future__ import annotations

from functools import cache
from typing import Callable, Optional

from gameengine.game import Cell, CellBoard, Fork, Player
from gameengine.utils import find_winning_cell

from .placement import GetState, Placement

_get_state: Optional[GetState] = None
_find_fork: Optional[Callable[[CellBoard], Optional[Fork]]] = None


def configure(get_state: GetState,
              find_fork: Optional[Callable[[CellBoard], Optional[Fork]]] = None) -> None:
    """Inject the rules the placements should use (dependency inversion)."""
    global _get_state, _find_fork
    _get_state = get_state
    _find_fork = find_fork


def _state() -> GetState:
    if _get_state is None:
        raise RuntimeError("call placements.configure(rule_engine.get_state) first")
    return _get_state


class OffensivePlacement(Placement):
    @staticmethod
    @cache
    def get() -> "OffensivePlacement":
        return OffensivePlacement()

    def place(self, board: CellBoard, player: Player) -> Optional[Cell]:
        return find_winning_cell(board, player, _state())

    def next(self) -> Placement:
        return DefensivePlacement.get()


class DefensivePlacement(Placement):
    @staticmethod
    @cache
    def get() -> "DefensivePlacement":
        return DefensivePlacement()

    def place(self, board: CellBoard, player: Player) -> Optional[Cell]:
        # The cell where the OPPONENT would win is the cell we must take.
        return find_winning_cell(board, player.flip(), _state())

    def next(self) -> Placement:
        return ForkPlacement.get()


class ForkPlacement(Placement):
    """Play the cell that creates a fork for us. Uses the rule engine's fork
    detection through the injected `_find_fork` function."""

    @staticmethod
    @cache
    def get() -> "ForkPlacement":
        return ForkPlacement()

    def place(self, board: CellBoard, player: Player) -> Optional[Cell]:
        if _find_fork is None:
            return None
        fork = _find_fork(board)
        if fork is not None and fork.player == player:
            return fork.cell
        return None

    def next(self) -> Placement:
        return CenterPlacement.get()


class CenterPlacement(Placement):
    @staticmethod
    @cache
    def get() -> "CenterPlacement":
        return CenterPlacement()

    def place(self, board: CellBoard, player: Player) -> Optional[Cell]:
        return Cell(1, 1) if board.get_symbol(1, 1) is None else None

    def next(self) -> Placement:
        return CornerPlacement.get()


class CornerPlacement(Placement):
    # This series first computed corners in a loop with clever index maths,
    # then listed them explicitly - simpler to read.
    CORNERS = (Cell(0, 0), Cell(0, 2), Cell(2, 0), Cell(2, 2))

    @staticmethod
    @cache
    def get() -> "CornerPlacement":
        return CornerPlacement()

    def place(self, board: CellBoard, player: Player) -> Optional[Cell]:
        for corner in self.CORNERS:
            if board.get_symbol(corner.row, corner.col) is None:
                return corner
        return None

    def next(self) -> Optional[Placement]:
        return None          # end of the chain
