"""
Chapter 5 tests: forks, the builder, and extending the rule engine without
modifying it.
"""
import unittest

from gameengine.api.rule_engine import RuleEngine
from gameengine.game import Cell, Fork, GameInfoBuilder, GameState, Player, Rule
from tests.test_rule_engine import board_from


class ForkTest(unittest.TestCase):
    """Chapter 7 meaning of a fork: a CELL that gives a player two threats."""

    def setUp(self):
        self.rules = RuleEngine()

    def test_corner_fork_cell_is_found(self):
        # X . .
        # . O .      X playing (0,2) threatens (0,1) AND (1,2): a fork.
        # . . X
        info = self.rules.get_info(board_from(["X..", ".O.", "..X"]))
        self.assertTrue(info.has_fork)
        self.assertEqual(info.fork, Fork(Player("X"), Cell(0, 2)))

    def test_no_fork_on_a_quiet_board(self):
        info = self.rules.get_info(board_from(["X..", "...", "..."]))
        self.assertIsNone(info.fork)
        self.assertEqual(info.number_of_moves, 1)


class BuilderTest(unittest.TestCase):
    def test_optional_fields_have_defaults(self):
        info = GameInfoBuilder().is_over(True).winner("O").build()
        self.assertEqual((info.is_over, info.winner, info.has_fork), (True, "O", False))


class OpenClosedTest(unittest.TestCase):
    def test_new_board_type_brings_its_own_rules(self):
        # Chapter 6 way to extend: a new board declares its rule set.
        # RuleEngine.get_state() is not modified.
        from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
        from gameengine.game import RuleSet

        class CentreWinsBoard(TicTacToeBoard):
            def get_rules(self):
                centre = Rule("centre wins",
                              lambda b: GameState(True, b.get_symbol(1, 1))
                              if b.get_symbol(1, 1) else GameState(False, None))
                return RuleSet([centre, *super().get_rules()])

        board = CentreWinsBoard()
        board.cells = board_from(["...", ".O.", "..."]).cells
        self.assertEqual(RuleEngine().get_state(board).winner, "O")
        self.assertFalse(RuleEngine().get_state(board_from(["...", ".O.", "..."])).is_over)


if __name__ == "__main__":
    unittest.main()
