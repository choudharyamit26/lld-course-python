"""
Chapter 6 tests: timers via GameConfig + Game (composition).

Time is injected: each move passes its own timestamp in milliseconds, so the
tests are deterministic.
"""
import unittest

from gameengine.api.rule_engine import RuleEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Cell, Game, GameConfig, Move, Player

X, O = Player("X"), Player("O")


class TimedGameTest(unittest.TestCase):
    def setUp(self):
        self.rules = RuleEngine()

    def test_untimed_game_ignores_time(self):
        game = Game(TicTacToeBoard(), GameConfig(timed=False))
        game.move(Move(Cell(0, 0), X), timestamp=10_000_000)
        self.assertFalse(self.rules.get_game_state(game).is_over)

    def test_move_too_slow_loses(self):
        game = Game(TicTacToeBoard(), GameConfig(timed=True, time_per_move=5_000))
        game.move(Move(Cell(0, 0), X), timestamp=1_000)     # 1 s: fine
        game.move(Move(Cell(1, 1), O), timestamp=7_000)     # 6 s: too slow
        state = self.rules.get_game_state(game)
        self.assertTrue(state.is_over)
        self.assertEqual(state.winner, "X")
        self.assertIsNone(game.board.get_symbol(1, 1), "a late move is not played")

    def test_total_time_per_player(self):
        game = Game(TicTacToeBoard(), GameConfig(timed=True, time_per_player=10_000))
        game.move(Move(Cell(0, 0), X), 6_000)    # X used 6 s
        game.move(Move(Cell(1, 1), O), 7_000)    # O used 1 s
        game.move(Move(Cell(0, 1), X), 12_000)   # X used 6+5 = 11 s > 10 s
        self.assertEqual(self.rules.get_game_state(game).winner, "O")

    def test_no_moves_after_timeout(self):
        game = Game(TicTacToeBoard(), GameConfig(timed=True, time_per_move=1))
        game.move(Move(Cell(0, 0), X), 5)
        with self.assertRaises(ValueError):
            game.move(Move(Cell(1, 1), O), 6)

    def test_board_knows_nothing_about_time(self):
        self.assertFalse(hasattr(TicTacToeBoard(), "time_used"))


if __name__ == "__main__":
    unittest.main()
