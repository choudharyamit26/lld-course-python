"""
TicTacToeBoard - chapter 8.

New:
* Symbol enum - the nested-loop cleanup: X and O were hard-coded in many places. The symbols that exist on a tic-tac-toe board are defined once, in
  an enum owned by the board, and the rule engine loops `for symbol in
  Symbol` instead of hard-coding "X"/"O".
  (This series considered giving Cell a symbol, but a chess cell holds a
  piece, a chain-reaction cell holds orbs... composition would suit it better than inheritance, but it isn't needed now, so it was skipped -
  don't build what you don't need.)
* representation() / from_representation(): a 9-character string such as
  "X.O.X....". Used by History (memento) and BoardProxy.
"""
from enum import Enum
from typing import Iterator, List, Optional

from gameengine.game import Cell, CellBoard, GameState, Move, Rule, RuleSet

EMPTY = "."


def find_streak(traversal, lines: int, length: int) -> GameState:
    for i in range(lines):
        start_of_streak = traversal(i, 0)
        possible_streak = start_of_streak is not None
        for j in range(1, length):
            if traversal(i, j) != start_of_streak:
                possible_streak = False
                break
        if possible_streak:
            return GameState(True, start_of_streak)
    return GameState(False, None)


class TicTacToeBoard(CellBoard):
    SIZE = 3
    _RULES: Optional[RuleSet] = None

    class Symbol(Enum):
        """The markers that can appear on this board."""
        X = "X"
        O = "O"

        @property
        def marker(self) -> str:
            return self.value

    def __init__(self) -> None:
        n = self.SIZE
        self.cells: List[List[Optional[str]]] = [[None] * n for _ in range(n)]

    # --------------------------------------------------------------- data
    def get_symbol(self, row: int, col: int) -> Optional[str]:
        return self.cells[row][col]

    def set_cell(self, cell: Cell, symbol: str) -> None:
        if symbol not in {s.marker for s in self.Symbol}:
            raise ValueError(f"unknown symbol {symbol!r}")
        if self.cells[cell.row][cell.col] is not None:
            raise ValueError(f"cell {cell} is already taken")
        self.cells[cell.row][cell.col] = symbol

    def move(self, move: Move) -> None:
        self.set_cell(move.cell, move.player.symbol)

    def move_count(self) -> int:
        return sum(1 for row in self.cells for c in row if c is not None)

    def empty_cells(self) -> Iterator[Cell]:
        for i in range(self.SIZE):
            for j in range(self.SIZE):
                if self.cells[i][j] is None:
                    yield Cell.get_cell(i, j)      # pooled (ch 10)

    def copy(self) -> "TicTacToeBoard":
        new_board = type(self)()
        new_board.cells = [row[:] for row in self.cells]
        return new_board

    # ------------------------------------------------- compact representation
    def representation(self) -> str:
        return "".join(c or EMPTY for row in self.cells for c in row)

    @classmethod
    def from_representation(cls, representation: str) -> "TicTacToeBoard":
        """'Define a constructor' that takes the light representation.
        This series found this cleaner than a full proxy."""
        n = cls.SIZE
        if len(representation) != n * n:
            raise ValueError("bad representation")
        board = cls()
        board.cells = [[None if ch == EMPTY else ch for ch in representation[r * n:(r + 1) * n]]
                       for r in range(n)]
        return board

    # --------------------------------------------------------------- rules
    def get_rules(self) -> RuleSet:
        cls = TicTacToeBoard
        if cls._RULES is None:
            n = cls.SIZE
            cls._RULES = (RuleSet()
                .add(Rule("row win", lambda b: find_streak(lambda i, j: b.get_symbol(i, j), n, n)))
                .add(Rule("column win", lambda b: find_streak(lambda i, j: b.get_symbol(j, i), n, n)))
                .add(Rule("diagonal win", lambda b: find_streak(lambda _, j: b.get_symbol(j, j), 1, n)))
                .add(Rule("reverse diagonal win",
                          lambda b: find_streak(lambda _, j: b.get_symbol(j, n - 1 - j), 1, n)))
                .add(Rule("full board draw",
                          lambda b: GameState(True, "-") if b.move_count() == n * n
                          else GameState(False, None))))
        return cls._RULES

    def __str__(self) -> str:
        n = self.SIZE
        return "\n---------\n".join(
            " | ".join(self.cells[r][c] or " " for c in range(n)) for r in range(n)
        )
