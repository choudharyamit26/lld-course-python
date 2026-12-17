"""
Chapter 4 - DRY: Don't Repeat Yourself.

HOW THIS SERIES APPLIES DRY
1. Put the duplicated blocks side by side.
       rows:     symbol at (i, j)
       columns:  symbol at (j, i)
       diagonal: symbol at (i, i)
       reverse:  symbol at (i, 2 - i)
2. List the small differences: only which cell is the j-th cell of line i changes. The streak check itself is identical.
3. Pass the difference in as a FUNCTION (Java's BiFunction, a Python lambda),
   and write the shared logic once: find_streak().

The ~60 line get_state() from chapter 2 shrinks to a few readable lines.

ITERATOR vs TRAVERSAL FUNCTION
This series also tries an Iterator (has_next/next over cells) and then goes
BACK to the function: an iterator only says "give me the next cell", so the
caller must separately remember the first symbol and the line it is on. A
traversal function `(i, j) -> symbol` answers "what is the j-th symbol of the
i-th line" directly - shorter and easier to read for THIS problem. See
`cells_of_line()` below for the iterator version so you can compare.

DON'T OVER-EXTRACT
Extracting everything into ultra generic helpers is like overfitting in machine learning: the code becomes rigid. Extract the
parts that are truly the same, keep the rest readable.
"""
from typing import Callable, Iterator, Optional

from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Board, Cell, GameState

# A "traversal" maps (line index, position in line) -> symbol in that cell.
Traversal = Callable[[int, int], Optional[str]]


class RuleEngine:
    def get_state(self, board: Board) -> GameState:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("unsupported board")
        n = TicTacToeBoard.SIZE

        # Each line of the board described ONLY by its traversal - the
        # differences that used to be hidden inside four copied loops.
        traversals = [
            lambda i, j: board.get_symbol(i, j),          # rows
            lambda i, j: board.get_symbol(j, i),          # columns
        ]
        for traversal in traversals:
            state = self.find_streak(traversal, lines=n, length=n)
            if state.is_over:
                return state

        # Diagonals are a single line each, so lines=1 and i is always 0.
        diagonals = [
            lambda _, j: board.get_symbol(j, j),          # diagonal
            lambda _, j: board.get_symbol(j, n - 1 - j),  # reverse diagonal
        ]
        for traversal in diagonals:
            state = self.find_streak(traversal, lines=1, length=n)
            if state.is_over:
                return state

        if board.move_count() == n * n:                    # no magic 9
            return GameState(True, "-")
        return GameState(False, None)

    @staticmethod
    def find_streak(traversal: Traversal, lines: int, length: int) -> GameState:
        """
        The ONE copy of the streak logic.

        For each line: take the start of the streak; if it is empty there is no
        possible streak; otherwise every other symbol must match it.
        """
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

    # ------------------------------------------------------------------
    # For comparison only: the ITERATOR version this series tried.
    # A Python generator is an iterator (it implements __next__).
    # ------------------------------------------------------------------
    @staticmethod
    def cells_of_line(start: Cell, d_row: int, d_col: int, length: int) -> Iterator[Cell]:
        """Yield the cells of one line starting at `start` in a direction."""
        for k in range(length):
            yield Cell(start.row + k * d_row, start.col + k * d_col)
