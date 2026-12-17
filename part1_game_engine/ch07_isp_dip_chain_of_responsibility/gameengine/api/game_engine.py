"""
GameEngine after Single Responsibility.

A game engine is what makes the game run: constructing a game and making moves belong to it. Finding out whether the game is complete, or suggesting moves, does not.

So GameEngine keeps exactly two jobs:
    start(type)       -> create a board
    move(board, move) -> make a move on the board

Rules moved to RuleEngine, intelligence moved to AIEngine.
"""
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import Board, Move


class GameEngine:
    def start(self, game_type: str) -> Board:
        if game_type == "TicTacToe":
            return TicTacToeBoard()
        raise ValueError(f"unknown game type {game_type!r}")

    def move(self, board: Board, move: Move) -> None:
        # No isinstance() check any more: every Board knows how to move
        # (polymorphism through the abstract Board.move()).
        board.move(move)
