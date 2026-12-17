"""
RuleEngine - chapter 7.

* get_state(): generic over any Board (runs board.get_rules()).
* get_info(): works for any CellBoard (depends on the abstraction - DIP),
  and reports a Fork object instead of loose has_fork/player fields.
"""
from typing import Optional

from gameengine.game import (Board, CellBoard, Fork, Game, GameInfo,
                             GameInfoBuilder, GameState, Move, Player)
from gameengine.utils import can_win_in_one


class RuleEngine:
    def get_state(self, board: Board) -> GameState:
        for rule in board.get_rules():
            state = rule.check(board)
            if state.is_over:
                return state
        return GameState(False, None)

    def get_game_state(self, game: Game) -> GameState:
        if game.timed_out_player is not None:
            return GameState(True, Player(game.timed_out_player).flip().symbol)
        return self.get_state(game.board)

    def get_info(self, board: CellBoard) -> GameInfo:
        state = self.get_state(board)
        builder = (GameInfoBuilder().is_over(state.is_over).winner(state.winner)
                   .number_of_moves(board.move_count()))
        if not state.is_over:
            builder.fork(self._find_fork(board))
        return builder.build()

    # ------------------------------------------------------------------
    # The labyrinth: player -> my cell -> opponent reply -> my next cell.
    # Several loops deep (two of them hidden in can_win_in_one). Chapter 8
    # names this smell and untangles it.
    # ------------------------------------------------------------------
    def _find_fork(self, board: CellBoard) -> Optional[Fork]:
        for player in (Player("X"), Player("O")):
            opponent = player.flip()
            for cell in board.empty_cells():
                after_mine = board.copy()
                after_mine.move(Move(cell, player))
                if self.get_state(after_mine).is_over:
                    continue                      # an immediate win is not a fork
                always_wins = True
                for reply in after_mine.empty_cells():
                    after_reply = after_mine.copy()
                    after_reply.move(Move(reply, opponent))
                    if (self.get_state(after_reply).winner == opponent.symbol
                            or not can_win_in_one(after_reply, player, self.get_state)):
                        always_wins = False
                        break
                if always_wins:
                    return Fork(player, cell)
        return None
