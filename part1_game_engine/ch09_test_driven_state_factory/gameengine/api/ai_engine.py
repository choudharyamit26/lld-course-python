"""
AIEngine - chapter 9.

The AI now has three levels of play, chosen by an if/else on the board:

    opening  (few moves)  -> basic move    (fast)
    middle game           -> smart move    (win or block only)
    late game             -> optimal move  (full placement chain)

this if/else looks like a state
machine (opening -> middle -> late), so this series TRIES the State pattern.
It fails - see experiments/state_pattern_attempt.py for the code and why.
The verdict: State is unsuited to this refactoring. The if/else stays until
chapter 10 replaces it with a Strategy + StrategyFactory.
"""
from typing import Optional

from gameengine import placements
from gameengine.api.rule_engine import RuleEngine
from gameengine.game import Cell, CellBoard, Move, Player
from gameengine.placements import OffensivePlacement, Placement
from gameengine.utils import find_winning_cell


class AIEngine:
    STARTING_MOVES = 2        # below this: opening
    MIDDLE_GAME_MOVES = 4     # below this: middle game

    def __init__(self, rule_engine: Optional[RuleEngine] = None) -> None:
        self.rule_engine = rule_engine or RuleEngine()
        placements.configure(self.rule_engine.get_state, self.rule_engine.find_fork)

    def suggest_move(self, player: Player, board: CellBoard) -> Move:
        moves = board.move_count()
        if moves < self.STARTING_MOVES:
            return self.get_basic_move(player, board)
        elif moves < self.MIDDLE_GAME_MOVES:
            return self.get_smart_move(player, board)
        else:
            return self.get_optimal_move(player, board)

    def get_basic_move(self, player: Player, board: CellBoard) -> Move:
        cell = next(board.empty_cells(), None)
        if cell is None:
            raise ValueError("no empty cell left")
        return Move(cell, player)

    def get_smart_move(self, player: Player, board: CellBoard) -> Move:
        for who in (player, player.flip()):
            cell = find_winning_cell(board, who, self.rule_engine.get_state)
            if cell is not None:
                return Move(cell, player)
        return self.get_basic_move(player, board)

    def get_optimal_move(self, player: Player, board: CellBoard) -> Move:
        placement: Optional[Placement] = OffensivePlacement.get()
        while placement is not None:
            cell: Optional[Cell] = placement.place(board, player)
            if cell is not None:
                return Move(cell, player)
            placement = placement.next()
        return self.get_basic_move(player, board)
