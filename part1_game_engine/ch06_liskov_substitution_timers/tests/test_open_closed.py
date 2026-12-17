"""
Chapter 5 tests: forks, the builder, and extending the rule engine without
modifying it.
"""
import unittest

from gameengine.api.rule_engine import RuleEngine
from gameengine.game import GameInfoBuilder, GameState, Player, Rule
from tests.test_rule_engine import board_from


class ForkTest(unittest.TestCase):
    def setUp(self):
        self.rules = RuleEngine()

    def test_classic_corner_fork(self):
        # X threatens the top row AND the left column -> O can block only one.
        # X X .
        # X O .
        # . . O       (O to move, X has two winning cells: (0,2) and (2,0))
        info = self.rules.get_info(board_from(["XX.", "XO.", "..O"]))
        self.assertFalse(info.is_over)
        self.assertTrue(info.has_fork)
        self.assertEqual(info.player, Player("X"))

    def test_no_fork_on_a_quiet_board(self):
        info = self.rules.get_info(board_from(["X..", ".O.", "..."]))
        self.assertFalse(info.has_fork)
        self.assertIsNone(info.player)
        self.assertEqual(info.number_of_moves, 2)

    def test_single_threat_is_not_a_fork(self):
        # X threatens one line only; O can block it.
        info = self.rules.get_info(board_from(["XX.", ".O.", "..."]))
        self.assertFalse(info.has_fork)


class BuilderTest(unittest.TestCase):
    def test_optional_fields_have_defaults(self):
        info = GameInfoBuilder().is_over(True).winner("O").build()
        self.assertEqual((info.is_over, info.winner, info.has_fork), (True, "O", False))

    def test_builder_validates(self):
        with self.assertRaises(ValueError):
            GameInfoBuilder().has_fork(True).build()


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
