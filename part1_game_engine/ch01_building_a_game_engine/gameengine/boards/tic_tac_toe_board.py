"""
The concrete board for tic-tac-toe.

A 3x3 grid of strings. An empty cell is None, otherwise "X" or "O".

Design question: where does get_cell()
belong? Only grid boards have cells (a card game does not), so get_cell()
lives here on the concrete TicTacToeBoard and NOT on the generic Board.
This is an early hint of the Interface Segregation Principle (chapter 7).
"""

from __future__ import annotations

from typing import List, Optional

from gameengine.game.models import Board, Cell, Move, Player


class TicTacToeBoard(Board):
    def __init__(self) -> None:
        # cells[row][col]; None means "empty".
        self.cells: List[List[Optional[str]]] = [[None] * 3 for _ in range(3)]

    def get_cell(self, row: int, col: int) -> Optional[str]:
        """Read one cell. Returns None if nobody has played there yet."""
        return self.cells[row][col]

    def set_cell(self, cell: Cell, symbol: str) -> None:
        """
        Write a symbol into a cell.

        Debugging note: this series adds validation here - a cell must only be set when that is actually possible.
        Without it a player could overwrite the opponent's symbol.
        """
        if self.cells[cell.row][cell.col] is not None:
            raise ValueError(f"cell {cell} is already taken")
        self.cells[cell.row][cell.col] = symbol

    def move(self, move: Move, player: Player) -> None:
        self.set_cell(move.cell, player.symbol)

    def __str__(self) -> str:
        # Pretty print used by main.py
        rows = []
        for r in range(3):
            rows.append(" | ".join(self.cells[r][c] or " " for c in range(3)))
        return "\n---------\n".join(rows)
