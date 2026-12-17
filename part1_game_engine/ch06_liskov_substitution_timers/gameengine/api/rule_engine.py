"""
RuleEngine - chapter 6.

get_state() no longer knows about tic-tac-toe or about a string-keyed map of
rule lists. It asks the board for its RuleSet and runs it:

    for rule in board.get_rules(): ...

Any Board subclass (chess, go...) works here as long as it honours the Board
contract - that is the Liskov Substitution Principle paying off.

get_info() (forks) is still tic-tac-toe specific; chapters 7-8 rework it.
"""
from typing import Optional

from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import (Board, Game, GameInfo, GameInfoBuilder, GameState,
                             Move, Player)


class RuleEngine:
    def get_state(self, board: Board) -> GameState:
        for rule in board.get_rules():
            state = rule.check(board)
            if state.is_over:
                return state
        return GameState(False, None)

    def get_game_state(self, game: Game) -> GameState:
        """
        State of a whole Game: a player who ran out of time loses.
        The rules of the BOARD are untouched; time is a Game concern.
        """
        if game.timed_out_player is not None:
            return GameState(True, Player(game.timed_out_player).flip().symbol)
        return self.get_state(game.board)

    # ------------------------------------------------------------- info
    def get_info(self, board: Board) -> GameInfo:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("fork detection only exists for tic-tac-toe")
        state = self.get_state(board)
        builder = (GameInfoBuilder().is_over(state.is_over).winner(state.winner)
                   .number_of_moves(board.move_count()))
        if not state.is_over:
            fork_player = self._find_fork(board)
            if fork_player is not None:
                builder.has_fork(True).player(fork_player)
        return builder.build()

    def _find_fork(self, board: TicTacToeBoard) -> Optional[Player]:
        for player in (Player("X"), Player("O")):
            opponent = player.flip()
            always_wins = True
            for reply in board.empty_cells():
                after_reply = board.copy()
                after_reply.move(Move(reply, opponent))
                if self.get_state(after_reply).winner == opponent.symbol:
                    always_wins = False
                    break
                if not self._can_win_in_one(player, after_reply):
                    always_wins = False
                    break
            if always_wins and board.move_count() > 0:
                return player
        return None

    def _can_win_in_one(self, player: Player, board: TicTacToeBoard) -> bool:
        for cell in board.empty_cells():
            trial = board.copy()
            trial.move(Move(cell, player))
            if self.get_state(trial).winner == player.symbol:
                return True
        return False
