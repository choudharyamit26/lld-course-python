"""
Chapter 10 - "Setting Timed Test Cases" + "Fixing bugs in Game Logic and
Factories". Each test pins one of the bugs documented in game/game.py.

Also note this series' self-criticism: its timeout test exercised Game AND
GameFactory together, so one failing test hid bugs in two places. Here the
factory has its own tests (FactoryUnitTest) and the game logic tests build
Game directly where possible.
"""
import unittest

from gameengine.api.rule_engine import RuleEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.factories import GameFactory
from gameengine.game import Cell, Game, GameConfig, Move, Player

X, O = Player("X"), Player("O")


def mv(r, c, p):
    return Move(Cell.get_cell(r, c), p)


class FactoryUnitTest(unittest.TestCase):
    def test_bug5_missing_limit_stays_none(self):
        config = GameFactory.create_config(max_time_per_move=None, max_time_per_player=None)
        self.assertEqual((config.timed, config.time_per_move, config.time_per_player),
                         (False, None, None))

    def test_untimed_factory_game_never_times_out(self):
        game = GameFactory.create_game()
        game.move(mv(0, 0, X), 10_000_000)
        self.assertIsNone(game.winner)


class GameLogicTest(unittest.TestCase):
    def timed_game(self, **limits):
        config = GameFactory.create_config(**limits)
        return Game(TicTacToeBoard(), config, 0, RuleEngine().get_state)

    def test_timeout_sets_opponent_as_winner(self):
        game = self.timed_game(max_time_per_player=60_000)
        game.move(mv(0, 0, X), 10_000)
        game.move(mv(1, 1, O), 75_000)          # O used 65 s > 60 s
        self.assertEqual(game.winner, "X")

    def test_bug1_no_moves_after_winner(self):
        game = self.timed_game(max_time_per_move=1_000)
        game.move(mv(0, 0, X), 5_000)
        with self.assertRaises(ValueError):
            game.move(mv(1, 1, O), 5_100)

    def test_bug2_timed_out_move_is_not_played(self):
        game = self.timed_game(max_time_per_move=1_000)
        game.move(mv(0, 0, X), 5_000)
        self.assertIsNone(game.board.get_symbol(0, 0))
        self.assertEqual(game.winner, "O")

    def test_bug3_winning_move_sets_winner(self):
        game = self.timed_game(max_time_per_move=10_000)
        t = 0
        for cell, p in [((0, 0), X), ((1, 0), O), ((0, 1), X), ((1, 1), O), ((0, 2), X)]:
            t += 1_000
            game.move(mv(*cell, p), t)
        self.assertEqual(game.winner, "X")

    def test_no_winner_within_time(self):
        # 11 seconds available and one move spent 5 of them
        game = self.timed_game(max_time_per_player=11_000)
        game.move(mv(0, 0, X), 5_000)
        self.assertIsNone(game.winner)

    def test_undo_clears_winner(self):
        game = self.timed_game(max_time_per_move=10_000)
        for t, (cell, p) in enumerate([((0, 0), X), ((1, 0), O), ((0, 1), X),
                                       ((1, 1), O), ((0, 2), X)], start=1):
            game.move(mv(*cell, p), t * 1000)
        game.undo()
        self.assertIsNone(game.winner)


class ObjectPoolTest(unittest.TestCase):
    def test_same_cell_object_is_reused(self):
        self.assertIs(Cell.get_cell(2, 1), Cell.get_cell(2, 1))
        self.assertEqual(Cell(2, 1), Cell.get_cell(2, 1))       # old style still equal

    def test_board_hands_out_pooled_cells(self):
        self.assertIs(next(TicTacToeBoard().empty_cells()), Cell.get_cell(0, 0))


if __name__ == "__main__":
    unittest.main()
