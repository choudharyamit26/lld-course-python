"""
Refactoring safety net for the DRY change.

The SKILL of this chapter: before refactoring get_state(), pin its behaviour
with tests covering every branch (rows, columns, both diagonals, draw,
in progress). If all pass after the refactor, behaviour did not change.
"""
import unittest

from gameengine.api.rule_engine import RuleEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Cell, Move, Player


def board_from(layout):
    """Build a board from strings like ['XO.', '...', '...'] ('.' = empty)."""
    board = TicTacToeBoard()
    for r, row in enumerate(layout):
        for c, sym in enumerate(row):
            if sym != ".":
                board.move(Move(Cell(r, c), Player(sym)))
    return board


class GetStateTest(unittest.TestCase):
    def setUp(self):
        self.rules = RuleEngine()

    def check(self, layout, over, winner):
        state = self.rules.get_state(board_from(layout))
        self.assertEqual((state.is_over, state.winner), (over, winner), layout)

    def test_every_row(self):
        self.check(["XXX", "O.O", "..."], True, "X")
        self.check(["X.X", "OOO", "X.."], True, "O")
        self.check(["X.X", "...", "OOO"], True, "O")

    def test_every_column(self):
        for c in range(3):
            layout = ["...", "...", "..."]
            layout = [row[:c] + "O" + row[c + 1:] for row in layout]
            self.check(layout, True, "O")

    def test_diagonals(self):
        self.check(["X..", ".X.", "..X"], True, "X")
        self.check(["..O", ".O.", "O.."], True, "O")

    def test_draw_and_running(self):
        self.check(["XOX", "XOO", "OXX"], True, "-")
        self.check(["XO.", "...", "..."], False, None)
        self.check(["...", "...", "..."], False, None)


class IteratorTest(unittest.TestCase):
    def test_empty_cells_iterator(self):
        board = board_from(["XO.", "...", "..."])
        self.assertEqual(next(board.empty_cells()), Cell(0, 2))
        self.assertEqual(len(list(board.empty_cells())), 7)

    def test_line_iterator(self):
        cells = list(RuleEngine.cells_of_line(Cell(0, 2), 1, -1, 3))
        self.assertEqual(cells, [Cell(0, 2), Cell(1, 1), Cell(2, 0)])


if __name__ == "__main__":
    unittest.main()
