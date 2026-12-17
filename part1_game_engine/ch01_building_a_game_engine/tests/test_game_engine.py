"""
Chapter 1 has no tests in this series (they arrive in chapter 2). We add a few
here anyway so that you can check the "bad" code is at least CORRECT - the
series' rule: correctness comes first.

Run from this chapter's folder:   python -m unittest -v
"""

import unittest

from gameengine.api.game_engine import GameEngine
from gameengine.game.models import Cell, Move, Player


class IsCompleteTest(unittest.TestCase):
    def setUp(self):
        self.engine = GameEngine()
        self.board = self.engine.start("TicTacToe")
        self.x, self.o = Player("X"), Player("O")

    def play(self, player, *cells):
        for r, c in cells:
            self.engine.move(self.board, player, Move(Cell(r, c)))

    def test_empty_board_is_not_complete(self):
        # This is the null-pointer bug the debugging walkthrough in chapter 1.
        self.assertFalse(self.engine.is_complete(self.board).is_over)

    def test_row_win(self):
        self.play(self.x, (1, 0), (1, 1), (1, 2))
        self.assertEqual(self.engine.is_complete(self.board).winner, "X")

    def test_column_win(self):
        self.play(self.o, (0, 2), (1, 2), (2, 2))
        self.assertEqual(self.engine.is_complete(self.board).winner, "O")

    def test_diagonal_and_reverse_diagonal(self):
        self.play(self.x, (0, 0), (1, 1), (2, 2))
        self.assertEqual(self.engine.is_complete(self.board).winner, "X")
        board = self.engine.start("TicTacToe")
        for r, c in [(0, 2), (1, 1), (2, 0)]:
            self.engine.move(board, self.o, Move(Cell(r, c)))
        self.assertEqual(self.engine.is_complete(board).winner, "O")

    def test_draw(self):
        # X O X / X O O / O X X  -> nobody wins
        layout = ["XOX", "XOO", "OXX"]
        for r, row in enumerate(layout):
            for c, sym in enumerate(row):
                self.engine.move(self.board, Player(sym), Move(Cell(r, c)))
        result = self.engine.is_complete(self.board)
        self.assertTrue(result.is_over)
        self.assertEqual(result.winner, "-")

    def test_cannot_overwrite_a_cell(self):
        self.play(self.x, (0, 0))
        with self.assertRaises(ValueError):
            self.play(self.o, (0, 0))

    def test_ai_plays_first_empty_cell(self):
        self.play(self.x, (0, 0))
        self.assertEqual(self.engine.suggest_move(self.o, self.board).cell, Cell(0, 1))


if __name__ == "__main__":
    unittest.main()
