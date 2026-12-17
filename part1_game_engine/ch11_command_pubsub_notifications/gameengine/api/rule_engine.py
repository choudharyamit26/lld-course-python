"""
RuleEngine - chapter 8: escaping the five-level-deep for-loop labyrinth.

Five nested loops like this would not pass a real code review.

What this series does to the fork finder, step by step:
1. Stop hard-coding players "X" and "O": loop over the board's Symbol enum.
2. Splitting nested loops into functions alone does not improve the logic, it is only slightly easier to read. The
   real win is REUSING logic we already wrote for the placements:
   "can I still win in one move" = find_winning_cell (offensive placement),
   "the opponent blocks me" = the defensive placement idea.
3. Only consider EMPTY cells (on a fresh look, the old code tried occupied cells - plainly wrong).
4. Return the fork cell directly instead of juggling flag variables.

Honest note: importing TicTacToeBoard.Symbol here re-couples the engine to
one board type (this is how this chapter does it). A next step would be a
`symbols()` method on CellBoard so the engine depends only on the abstraction.

The result reads like the definition of a fork:
    a cell is a fork for P if, after P plays it, P is not already done, and
    every opponent reply still leaves P a winning cell.
"""
from typing import Optional

from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import (Board, Cell, CellBoard, Fork, Game, GameInfo,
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
        """Chapter 10: Game tracks its own winner (timeouts included)."""
        if game.winner is not None:
            return GameState(True, game.winner)
        return self.get_state(game.board)

    def get_info(self, board: CellBoard) -> GameInfo:
        state = self.get_state(board)
        builder = (GameInfoBuilder().is_over(state.is_over).winner(state.winner)
                   .number_of_moves(board.move_count()))
        if not state.is_over:
            builder.fork(self.find_fork(board))
        return builder.build()

    # --------------------------------------------------------- fork finder
    def find_fork(self, board: CellBoard) -> Optional[Fork]:
        for symbol in TicTacToeBoard.Symbol:                    # no hard-coded X/O
            player = Player(symbol.marker)
            for cell in board.empty_cells():                    # empty cells only
                if self._is_fork_cell(board, player, cell):
                    return Fork(player, cell)
        return None

    def _is_fork_cell(self, board: CellBoard, player: Player, cell: Cell) -> bool:
        after_mine = board.copy()
        after_mine.move(Move(cell, player))
        if self.get_state(after_mine).is_over:
            return False                                         # a win, not a fork
        return all(self._still_wins_after(after_mine, player, reply)
                   for reply in after_mine.empty_cells())

    def _still_wins_after(self, board: CellBoard, player: Player, reply: Cell) -> bool:
        after_reply = board.copy()
        after_reply.move(Move(reply, player.flip()))
        if self.get_state(after_reply).is_over:
            return False                                         # opponent won/drew
        return can_win_in_one(after_reply, player, self.get_state)   # reuse!
