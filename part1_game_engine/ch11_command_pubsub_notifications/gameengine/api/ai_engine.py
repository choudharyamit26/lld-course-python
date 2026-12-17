"""
AIEngine - chapter 10: one line of real logic.

    strategy = factory.create_strategy(board, player)   # which algorithm?
    return strategy.get_optimal_move(board, player)     # run it

One line: get the best strategy, then ask it for the best move. The engine doesn't know which strategies exist or how they
work; adding one never touches this class (open-closed for AIEngine).

get_basic_move / get_smart_move / get_optimal_move are kept as thin
wrappers so older callers and tests keep working (backward compatible).
"""
from typing import Optional

from gameengine import placements
from gameengine.api.rule_engine import RuleEngine
from gameengine.game import CellBoard, Move, Player
from gameengine.strategies import (BasicStrategy, OptimalStrategy, SmartStrategy,
                                   StrategyFactory)


class AIEngine:
    def __init__(self, rule_engine: Optional[RuleEngine] = None) -> None:
        self.rule_engine = rule_engine or RuleEngine()
        placements.configure(self.rule_engine.get_state, self.rule_engine.find_fork)
        self.strategy_factory = StrategyFactory(self.rule_engine.get_state)

    def suggest_move(self, player: Player, board: CellBoard) -> Move:
        strategy = self.strategy_factory.create_strategy(board, player)
        return strategy.get_optimal_move(board, player)

    # Backward-compatible helpers
    def get_basic_move(self, player: Player, board: CellBoard) -> Move:
        return BasicStrategy().get_optimal_move(board, player)

    def get_smart_move(self, player: Player, board: CellBoard) -> Move:
        return SmartStrategy(self.rule_engine.get_state).get_optimal_move(board, player)

    def get_optimal_move(self, player: Player, board: CellBoard) -> Move:
        return OptimalStrategy().get_optimal_move(board, player)
