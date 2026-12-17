"""
Chapter 10 - Strategy pattern tests.
"""
import unittest

from gameengine.api.ai_engine import AIEngine
from gameengine.api.rule_engine import RuleEngine
from gameengine.game import Cell, Player
from gameengine.strategies import (BasicStrategy, OptimalStrategy, SmartStrategy, Strategy,
                                   StrategyFactory)
from tests.test_rule_engine import board_from

X, O = Player("X"), Player("O")


class StrategyFactoryTest(unittest.TestCase):
    def setUp(self):
        self.factory = StrategyFactory(RuleEngine().get_state)

    def test_input_picks_the_strategy(self):
        self.assertIsInstance(self.factory.create_strategy(board_from(["...", "...", "..."]), X),
                              BasicStrategy)
        self.assertIsInstance(self.factory.create_strategy(board_from(["X..", ".O.", "..."]), X),
                              SmartStrategy)
        self.assertIsInstance(self.factory.create_strategy(board_from(["XO.", "XO.", "..."]), X),
                              OptimalStrategy)


class StrategiesAreInterchangeableTest(unittest.TestCase):
    def test_every_strategy_returns_a_legal_move(self):
        AIEngine()  # configures the placements
        board = board_from(["XO.", ".X.", "..."])
        for strategy in (BasicStrategy(), SmartStrategy(RuleEngine().get_state), OptimalStrategy()):
            self.assertIsInstance(strategy, Strategy)
            move = strategy.get_optimal_move(board, O)
            self.assertIsNone(board.get_symbol(move.cell.row, move.cell.col))

    def test_smart_blocks_basic_does_not(self):
        # X threatens (1,0). Smart blocks it; basic just takes the first free cell.
        board = board_from(["O..", ".XX", "..."])
        self.assertEqual(SmartStrategy(RuleEngine().get_state).get_optimal_move(board, O).cell,
                         Cell(1, 0))
        self.assertEqual(BasicStrategy().get_optimal_move(board, O).cell, Cell(0, 1))


if __name__ == "__main__":
    unittest.main()
