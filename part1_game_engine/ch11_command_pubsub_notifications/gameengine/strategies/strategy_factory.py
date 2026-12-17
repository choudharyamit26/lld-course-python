"""
StrategyFactory - picks the algorithm from the input (board + player).

A simple factory that does one thing: pick a strategy based on the board and the player. Neither the factory nor the AI engine knows how the move is computed.

HONEST ASSESSMENT: the strategy factory still does not follow open-closed, but the AI engine does. The if/else moved here; adding a strategy still edits this factory - but the problem now lives in a place meant for it. The AIEngine itself is now closed for modification.
"""
from typing import Callable

from gameengine.game import CellBoard, GameState, Player

from .strategies import BasicStrategy, OptimalStrategy, SmartStrategy
from .strategy import Strategy


class StrategyFactory:
    STARTING_MOVES = 2
    MIDDLE_GAME_MOVES = 4

    def __init__(self, get_state: Callable[[CellBoard], GameState]) -> None:
        self.get_state = get_state

    def create_strategy(self, board: CellBoard, player: Player) -> Strategy:
        moves = board.move_count()
        if moves < self.STARTING_MOVES:
            return BasicStrategy()
        if moves < self.MIDDLE_GAME_MOVES:
            return SmartStrategy(self.get_state)
        return OptimalStrategy()
