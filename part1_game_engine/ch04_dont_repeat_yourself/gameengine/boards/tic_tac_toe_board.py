"""
TicTacToeBoard - chapter 4 changes:

* SIZE = 3 replaces the magic numbers 3 and 9 scattered around the code.
* get_cell() renamed get_symbol(): it returns a symbol, not a Cell object.
  Good names are part of readability.
* empty_cells() is an ITERATOR (a Python generator). The AI used to repeat the
  same double for-loop in two methods to find empty cells; now both reuse
  this one. Here an iterator is the right tool: callers only need the next empty cell; they don't need to compare cells with each other.
"""
from typing import Iterator, List, Optional

from gameengine.game import Board, Cell, Move


class TicTacToeBoard(Board):
    SIZE = 3

    def __init__(self) -> None:
        n = self.SIZE
        self.cells: List[List[Optional[str]]] = [[None] * n for _ in range(n)]

    def get_symbol(self, row: int, col: int) -> Optional[str]:
        return self.cells[row][col]

    def set_cell(self, cell: Cell, symbol: str) -> None:
        if self.cells[cell.row][cell.col] is not None:
            raise ValueError(f"cell {cell} is already taken")
        self.cells[cell.row][cell.col] = symbol

    def move(self, move: Move) -> None:
        self.set_cell(move.cell, move.player.symbol)

    def move_count(self) -> int:
        return sum(1 for row in self.cells for c in row if c is not None)

    def empty_cells(self) -> Iterator[Cell]:
        """Iterator design pattern: walk the empty cells in row-major order."""
        for i in range(self.SIZE):
            for j in range(self.SIZE):
                if self.cells[i][j] is None:
                    yield Cell(i, j)

    def copy(self) -> "TicTacToeBoard":
        new_board = TicTacToeBoard()
        new_board.cells = [row[:] for row in self.cells]
        return new_board

    def __str__(self) -> str:
        n = self.SIZE
        return "\n---------\n".join(
            " | ".join(self.cells[r][c] or " " for c in range(n)) for r in range(n)
        )
