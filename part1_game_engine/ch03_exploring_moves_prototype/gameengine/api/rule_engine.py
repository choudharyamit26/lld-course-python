"""
RuleEngine - the universal truths of the game.

This chapter asks: who decides whether a game is complete - the game engine or
the AI? Answer: neither. These are universal truths of the game: the AI does not decide them, but they are not part of making moves
or constructing a board either." They belong in a rule engine.

The algorithm is unchanged from chapter 1 (still duplicated - DRY comes in
chapter 4). SRP is about WHERE code lives, not yet about how good it is:
"SRP is necessary, not sufficient."
"""
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Board, GameState


class RuleEngine:
    def get_state(self, board: Board) -> GameState:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("unsupported board")

        # rows
        for i in range(3):
            first = board.get_cell(i, 0)
            if first is not None and all(board.get_cell(i, j) == first for j in range(1, 3)):
                return GameState(True, first)
        # columns
        for i in range(3):
            first = board.get_cell(0, i)
            if first is not None and all(board.get_cell(j, i) == first for j in range(1, 3)):
                return GameState(True, first)
        # diagonal
        first = board.get_cell(0, 0)
        if first is not None and all(board.get_cell(i, i) == first for i in range(1, 3)):
            return GameState(True, first)
        # reverse diagonal
        first = board.get_cell(0, 2)
        if first is not None and all(board.get_cell(i, 2 - i) == first for i in range(1, 3)):
            return GameState(True, first)
        # draw
        filled = sum(1 for i in range(3) for j in range(3) if board.get_cell(i, j) is not None)
        if filled == 9:
            return GameState(True, "-")
        return GameState(False, None)
