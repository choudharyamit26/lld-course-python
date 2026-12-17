"""
Chapter 3 tests: the smart AI and the Prototype copy.

Notice how the chapter 2 tests had to change: they assumed the "first empty
cell" AI. This series warns that unit tests change when algorithms change -
that's the price, and it's still worth paying.
"""
import unittest

from gameengine.api.ai_engine import AIEngine
from gameengine.api.game_engine import GameEngine
from gameengine.api.rule_engine import RuleEngine
from gameengine.game import Cell, Move, Player

X, O = Player("X"), Player("O")


class SmartAITest(unittest.TestCase):
    def setUp(self):
        self.game_engine = GameEngine()
        self.ai = AIEngine()
        self.rules = RuleEngine()
        self.board = self.game_engine.start("TicTacToe")

    def place(self, player, *cells):
        for r, c in cells:
            self.game_engine.move(self.board, Move(Cell(r, c), player))

    def test_ai_takes_a_winning_move(self):
        self.place(O, (0, 0), (0, 1))
        self.place(X, (1, 1), (2, 2))
        self.assertEqual(self.ai.suggest_move(O, self.board).cell, Cell(0, 2))

    def test_ai_blocks_the_opponent(self):
        self.place(X, (1, 0), (1, 1))
        self.place(O, (0, 0))
        self.assertEqual(self.ai.suggest_move(O, self.board).cell, Cell(1, 2))

    def test_offence_beats_defence(self):
        # Both O and X can win; O should prefer winning over blocking.
        self.place(O, (0, 0), (0, 1))
        self.place(X, (1, 0), (1, 1))
        self.assertEqual(self.ai.suggest_move(O, self.board).cell, Cell(0, 2))

    def test_exploring_does_not_change_the_real_board(self):
        self.place(X, (1, 0), (1, 1))
        self.place(O, (0, 0))
        before = [row[:] for row in self.board.cells]
        self.ai.suggest_move(O, self.board)
        self.assertEqual(before, self.board.cells)


class PrototypeTest(unittest.TestCase):
    def test_copy_is_deep(self):
        board = GameEngine().start("TicTacToe")
        board_copy = board.copy()
        board_copy.move(Move(Cell(0, 0), X))
        self.assertIsNone(board.get_symbol(0, 0), "a shallow copy would leak this move")
        self.assertEqual(board_copy.get_symbol(0, 0), "X")


if __name__ == "__main__":
    unittest.main()
