"""
AIEngine - the "intelligence" pulled out of GameEngine.

First called GameManager in this chapter, then renamed: "Now AI engine will
suggest moves." Good names matter - suggest_move() on an AIEngine reads
naturally, on a GameEngine it did not.

Still the simple strategy: first empty cell. Chapter 3 makes it smart.
"""
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Board, Cell, Move, Player


class AIEngine:
    def suggest_move(self, player: Player, board: Board) -> Move:
        if not isinstance(board, TicTacToeBoard):
            raise ValueError("unsupported board")
        for i in range(3):
            for j in range(3):
                if board.get_cell(i, j) is None:
                    return Move(Cell(i, j), player)
        raise ValueError("no empty cell left")
