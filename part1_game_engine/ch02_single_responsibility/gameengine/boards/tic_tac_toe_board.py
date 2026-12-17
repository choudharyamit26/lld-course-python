"""
TicTacToeBoard implements the abstract Board.move().

Because Board declares move() as abstract, Python refuses to create a
TicTacToeBoard until this class provides move(). The type system (abc) is
checking our design for us.
"""
from typing import List, Optional

from gameengine.game import Board, Cell, Move


class TicTacToeBoard(Board):
    def __init__(self) -> None:
        self.cells: List[List[Optional[str]]] = [[None] * 3 for _ in range(3)]

    def get_cell(self, row: int, col: int) -> Optional[str]:
        return self.cells[row][col]

    def set_cell(self, cell: Cell, symbol: str) -> None:
        # Validate at the entry point: a taken cell cannot be overwritten.
        if self.cells[cell.row][cell.col] is not None:
            raise ValueError(f"cell {cell} is already taken")
        self.cells[cell.row][cell.col] = symbol

    def move(self, move: Move) -> None:
        # The move carries its own player now (SRP), so no extra argument.
        self.set_cell(move.cell, move.player.symbol)

    def __str__(self) -> str:
        return "\n---------\n".join(
            " | ".join(self.cells[r][c] or " " for c in range(3)) for r in range(3)
        )
