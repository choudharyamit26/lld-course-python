"""
Chapter 9: "create a test around the game object", then use a factory to
make those tests (and every other caller) simple.

Compare the two styles:
  before:  Game(TicTacToeBoard(), GameConfig(True, 120_000, 3_000), start_time=0)
  after:   GameFactory.create_game(max_time_per_move=3_000, max_time_per_player=120_000)
"""
import unittest

from gameengine.api.rule_engine import RuleEngine
from gameengine.factories import GameFactory
from gameengine.game import Cell, Move, Player

X, O = Player("X"), Player("O")


class GameFactoryTest(unittest.TestCase):
    def test_untimed_when_no_limits(self):
        game = GameFactory.create_game()
        self.assertFalse(game.config.timed)

    def test_timed_when_any_limit(self):
        self.assertTrue(GameFactory.create_game(max_time_per_move=3000).config.timed)
        self.assertTrue(GameFactory.create_game(max_time_per_player=60000).config.timed)

    def test_unknown_board(self):
        with self.assertRaises(ValueError):
            GameFactory.create_game("Chess")


class TimerTest(unittest.TestCase):
    """The behaviours this chapter wants: time is added to the right player,
    and a player can lose on time."""

    def setUp(self):
        self.rules = RuleEngine()

    def test_time_is_added_per_player(self):
        game = GameFactory.create_game(max_time_per_player=120_000)
        game.move(Move(Cell(0, 0), X), 2_000)
        game.move(Move(Cell(1, 1), O), 5_000)
        game.move(Move(Cell(0, 1), X), 6_000)
        self.assertEqual(game.time_used, {"X": 3_000, "O": 3_000})

    def test_per_move_timeout(self):
        game = GameFactory.create_game(max_time_per_move=3_000)
        game.move(Move(Cell(0, 0), X), 3_000)              # exactly on the limit: OK
        game.move(Move(Cell(1, 1), O), 6_001)              # 3001 ms: too slow
        self.assertEqual(self.rules.get_game_state(game).winner, "X")

    def test_both_limits_at_once(self):
        game = GameFactory.create_game(max_time_per_move=3_000, max_time_per_player=4_000)
        game.move(Move(Cell(0, 0), X), 2_500)
        game.move(Move(Cell(1, 1), O), 2_600)
        game.move(Move(Cell(0, 1), X), 5_000)              # move 2.4s ok, total 4.9s > 4s
        self.assertEqual(self.rules.get_game_state(game).winner, "O")


if __name__ == "__main__":
    unittest.main()
