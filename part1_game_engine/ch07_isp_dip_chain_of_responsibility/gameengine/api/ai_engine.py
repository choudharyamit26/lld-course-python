"""
AIEngine - chapter 7: multiple AI personalities.

  * fast AI  - get_basic_move(): first empty cell. Cheap.
  * smart AI - get_optimal_move(): walks the placement chain.

suggest_move() picks the personality (still with the STARTING_MOVES
threshold from chapter 3).

DEPENDENCY INVERSION
Do not depend on concrete classes here; invert the dependency so it points at a higher-level abstraction. The AIEngine only knows:
  * CellBoard  (not TicTacToeBoard)
  * Placement  (not the five concrete tactics - only the head of the chain)
Dependency inversion is how open-closed is achieved: new
tactics or new cell boards need no change here.
"""
from gameengine.api.rule_engine import RuleEngine
from gameengine.game import Cell, CellBoard, Move, Player
from gameengine import placements
from gameengine.placements import OffensivePlacement, Placement


class AIEngine:
    STARTING_MOVES = 3

    def __init__(self, rule_engine: RuleEngine = None) -> None:
        # Injected (with a default) so tests can pass their own.
        self.rule_engine = rule_engine or RuleEngine()
        placements.configure(self.rule_engine.get_state,
                             lambda board: self.rule_engine.get_info(board).fork)

    def suggest_move(self, player: Player, board: CellBoard) -> Move:
        if board.move_count() < self.STARTING_MOVES:
            return self.get_basic_move(player, board)
        return self.get_optimal_move(player, board)

    def get_basic_move(self, player: Player, board: CellBoard) -> Move:
        cell = next(board.empty_cells(), None)
        if cell is None:
            raise ValueError("no empty cell left")
        return Move(cell, player)

    def get_optimal_move(self, player: Player, board: CellBoard) -> Move:
        placement: Placement = OffensivePlacement.get()
        while placement is not None:
            cell: Cell = placement.place(board, player)
            if cell is not None:
                return Move(cell, player)
            placement = placement.next()
        return self.get_basic_move(player, board)
