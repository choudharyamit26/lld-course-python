"""
TicTacToeBoard with copy() (Prototype) and a move counter.

WATCH OUT FOR SHALLOW COPIES (this series warns about this):

    new.cells = self.cells            # WRONG: both boards share one grid
    new.cells = list(self.cells)      # STILL WRONG: rows are shared lists
    new.cells = [row[:] for row in self.cells]   # right: copy every row

A shallow copy means a "what if" move on the copy would silently appear on
the real board. tests/test_prototype.py proves our copy is deep.
"""
from typing import List, Optional

from gameengine.game import Board, Cell, Move


class TicTacToeBoard(Board):
    def __init__(self) -> None:
        self.cells: List[List[Optional[str]]] = [[None] * 3 for _ in range(3)]

    def get_cell(self, row: int, col: int) -> Optional[str]:
        return self.cells[row][col]

    def set_cell(self, cell: Cell, symbol: str) -> None:
        if self.cells[cell.row][cell.col] is not None:
            raise ValueError(f"cell {cell} is already taken")
        self.cells[cell.row][cell.col] = symbol

    def move(self, move: Move) -> None:
        self.set_cell(move.cell, move.player.symbol)

    def move_count(self) -> int:
        """How many symbols are on the board. The AI uses this."""
        return sum(1 for row in self.cells for c in row if c is not None)

    # ---------------------------------------------------------- Prototype
    def copy(self) -> "TicTacToeBoard":
        new_board = TicTacToeBoard()
        new_board.cells = [row[:] for row in self.cells]   # deep copy of the grid
        return new_board

    def __str__(self) -> str:
        return "\n---------\n".join(
            " | ".join(self.cells[r][c] or " " for c in range(3)) for r in range(3)
        )
