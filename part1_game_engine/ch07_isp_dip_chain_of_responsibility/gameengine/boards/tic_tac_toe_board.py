"""
TicTacToeBoard - chapter 7: implements CellBoard (interface segregation).

It is a Board (move/copy/get_rules) AND a board made of cells
(get_symbol/empty_cells/move_count). Code that needs cells (rules, AI
placements) depends on the CellBoard abstraction, not on this class -
that's Dependency Inversion.

The RuleSet is built once (class attribute) and shared by all boards: rules
are stateless functions, so sharing them is safe and saves allocations.
"""
from typing import Iterator, List, Optional

from gameengine.game import Cell, CellBoard, GameState, Move, Rule, RuleSet


def find_streak(traversal, lines: int, length: int) -> GameState:
    """DRY streak finder (chapter 4)."""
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

    def __init__(self) -> None:
        n = self.SIZE
        self.cells: List[List[Optional[str]]] = [[None] * n for _ in range(n)]

    # ------------------------------------------------------------ data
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
        for i in range(self.SIZE):
            for j in range(self.SIZE):
                if self.cells[i][j] is None:
                    yield Cell(i, j)

    def copy(self) -> "TicTacToeBoard":
        new_board = type(self)()          # keeps subclasses working too
        new_board.cells = [row[:] for row in self.cells]
        return new_board

    # ----------------------------------------------------------- rules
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
