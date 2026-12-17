"""
Board helpers shared by the rule engine and the AI placements.

They depend on CellBoard (an abstraction), not on TicTacToeBoard: any
board with cells works. They take a `get_state` function so they don't need
to import the RuleEngine (no circular dependency, and the caller chooses
which rules apply - dependency inversion again).
"""
from typing import Callable, Optional

from gameengine.game import Cell, CellBoard, GameState, Move, Player

GetState = Callable[[CellBoard], GameState]


def find_winning_cell(board: CellBoard, player: Player, get_state: GetState) -> Optional[Cell]:
    """A cell where `player` wins immediately, or None (null object idea:
    'no such cell' is a normal answer, not an error)."""
    for cell in board.empty_cells():
        trial = board.copy()
        trial.move(Move(cell, player))
        if get_state(trial).winner == player.symbol:
            return cell
    return None


def can_win_in_one(board: CellBoard, player: Player, get_state: GetState) -> bool:
    return find_winning_cell(board, player, get_state) is not None
