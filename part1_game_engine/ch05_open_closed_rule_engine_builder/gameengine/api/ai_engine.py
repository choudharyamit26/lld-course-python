"""
AIEngine - chapter 4 (DRY).

Both get_basic_move() and _find_winning_cell() used to contain the same
"for i, for j, if empty" double loop. They now share board.empty_cells()
(an iterator), so the loop exists once, inside the board that owns the data.
"""
from typing import Optional

from gameengine.api.rule_engine import RuleEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Board, Cell, Move, Player


class AIEngine:
    STARTING_MOVES = 3

    def __init__(self) -> None:
        self.rule_engine = RuleEngine()

    def suggest_move(self, player: Player, board: Board) -> Move:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("unsupported board")
        if board.move_count() < self.STARTING_MOVES:
            return self.get_basic_move(player, board)
        return self.get_smart_move(player, board)

    def get_basic_move(self, player: Player, board: TicTacToeBoard) -> Move:
        cell = next(board.empty_cells(), None)
        if cell is None:
            raise ValueError("no empty cell left")
        return Move(cell, player)

    def get_smart_move(self, player: Player, board: TicTacToeBoard) -> Move:
        # offence first, then defence (same cell-finder, different player: DRY)
        for who in (player, player.flip()):
            cell = self._find_winning_cell(who, board)
            if cell is not None:
                return Move(cell, player)
        return self.get_basic_move(player, board)

    def _find_winning_cell(self, player: Player, board: TicTacToeBoard) -> Optional[Cell]:
        for cell in board.empty_cells():
            board_copy = board.copy()
            board_copy.move(Move(cell, player))
            if self.rule_engine.get_state(board_copy).winner == player.symbol:
                return cell
        return None
