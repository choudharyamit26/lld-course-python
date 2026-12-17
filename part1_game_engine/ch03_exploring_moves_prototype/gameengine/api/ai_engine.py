"""
Chapter 3 - a smarter AI that explores moves on board COPIES.

* Should callers choose between suggest_move() and suggest_smart_move()?
  No - most callers of the AI engine just want the smartest possible move.
  So there is ONE public method, suggest_move(), and the engine decides
  internally whether to play a basic (fast) or a smart (slower) move.
* Early in the game the game tree is huge and nobody can win yet, so a basic
  move is fine. Later the game tree is much shallower and wins are possible, so we think harder.
* The first version said `if moves < 2`. That is a magic number, oddly specific -> name it: STARTING_MOVES.

get_smart_move():
  1. Offence: if I can win right now, play that cell.
  2. Defence: if the opponent could win next move, block that cell.
  3. Otherwise: basic move.

Both checks play the move on board.copy() (Prototype) so the real board
never changes while we "think".
"""
from typing import Optional

from gameengine.api.rule_engine import RuleEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Board, Cell, Move, Player


class AIEngine:
    # Below this many moves on the board, nobody can be one move from winning,
    # so searching is pointless. A named constant instead of a magic number.
    STARTING_MOVES = 3

    def __init__(self) -> None:
        # The AI asks the RuleEngine "would this win?" - it does not
        # re-implement the rules (SRP from chapter 2).
        self.rule_engine = RuleEngine()

    def suggest_move(self, player: Player, board: Board) -> Move:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("unsupported board")
        if board.move_count() < self.STARTING_MOVES:
            return self.get_basic_move(player, board)
        return self.get_smart_move(player, board)

    # ------------------------------------------------------------ helpers
    def get_basic_move(self, player: Player, board: TicTacToeBoard) -> Move:
        for i in range(3):
            for j in range(3):
                if board.get_cell(i, j) is None:
                    return Move(Cell(i, j), player)
        raise ValueError("no empty cell left")

    def get_smart_move(self, player: Player, board: TicTacToeBoard) -> Move:
        # 1. victorious move
        winning = self._find_winning_cell(player, board)
        if winning is not None:
            return Move(winning, player)
        # 2. defensive move: where would the OPPONENT win? Block it.
        opponent_wins_at = self._find_winning_cell(player.flip(), board)
        if opponent_wins_at is not None:
            return Move(opponent_wins_at, player)
        # 3. nothing urgent
        return self.get_basic_move(player, board)

    def _find_winning_cell(self, player: Player, board: TicTacToeBoard) -> Optional[Cell]:
        """Try every empty cell on a COPY of the board (stateless exploration)."""
        for i in range(3):
            for j in range(3):
                if board.get_cell(i, j) is None:
                    board_copy = board.copy()                 # Prototype
                    board_copy.move(Move(Cell(i, j), player))
                    if self.rule_engine.get_state(board_copy).winner == player.symbol:
                        return Cell(i, j)
        return None
