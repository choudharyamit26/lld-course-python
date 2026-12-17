"""
The three concrete strategies (the old get_basic_move / get_smart_move /
get_optimal_move methods of AIEngine, each now its own class).

Each class only contains what IT needs: "Optimal strategy doesn't need
offense and defense, it doesn't need to be coupled with it. So smart
strategy has a need for offense and defense function."

All strategies depend on abstractions (CellBoard, Placement, injected
get_state) - dependency inversion again.
"""
from typing import Callable, Optional

from gameengine.game import Cell, CellBoard, GameState, Move, Player
from gameengine.placements import OffensivePlacement, Placement
from gameengine.utils import find_winning_cell

from .strategy import Strategy

GetState = Callable[[CellBoard], GameState]


class BasicStrategy(Strategy):
    """Fast: the first empty cell."""

    def get_optimal_move(self, board: CellBoard, player: Player) -> Move:
        cell = next(board.empty_cells(), None)
        if cell is None:
            raise ValueError("no empty cell left")
        return Move(cell, player)


class SmartStrategy(Strategy):
    """Win if possible, else block, else basic."""

    def __init__(self, get_state: GetState) -> None:
        self.get_state = get_state

    def get_optimal_move(self, board: CellBoard, player: Player) -> Move:
        for who in (player, player.flip()):          # offence, then defence
            cell = find_winning_cell(board, who, self.get_state)
            if cell is not None:
                return Move(cell, player)
        return BasicStrategy().get_optimal_move(board, player)


class OptimalStrategy(Strategy):
    """The full placement chain (chapter 7)."""

    def get_optimal_move(self, board: CellBoard, player: Player) -> Move:
        placement: Optional[Placement] = OffensivePlacement.get()
        while placement is not None:
            cell: Optional[Cell] = placement.place(board, player)
            if cell is not None:
                return Move(cell, player)
            placement = placement.next()
        return BasicStrategy().get_optimal_move(board, player)
