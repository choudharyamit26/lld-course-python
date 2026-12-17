"""
GameFactory - the FACTORY design pattern.

The problem, found while writing the timed-game test: creating ONE Game
needed six parameters (config, board, player, winner, last move time, max
times...). "Constructing a single game object is taking the developer time
to understand all of the parameters." Some parameters are essential, others
are implied by the kind of game you want.

This series first writes a "Game Creator" class, then names it properly:
A factory turns complex object creation into a simple call.

    GameFactory.create_game("TicTacToe")                         # leisure game
    GameFactory.create_game("TicTacToe", max_time_per_move=3000) # timed game

The factory derives `timed` itself: with no per-move and no per-player limit, the game is obviously not timed.

FACTORY vs BUILDER (both are creation patterns):
  * Builder  - many optional parameters, set one by one (GameInfoBuilder).
  * Factory  - creation needs DECISIONS / business logic; caller gives a few
               meaningful inputs and gets the right object.
A factory fits here because creation involves decisions, not because there are many parameters.

Multiple classes (server code, tests) reuse the factory, so the creation
logic lives in exactly one place.
"""
from typing import Optional

from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import CellBoard, Game, GameConfig


class GameFactory:
    @staticmethod
    def create_board(board_type: str) -> CellBoard:
        if board_type == "TicTacToe":
            return TicTacToeBoard()
        raise ValueError(f"unknown board type {board_type!r}")

    @staticmethod
    def create_game(board_type: str = "TicTacToe",
                    max_time_per_move: Optional[int] = None,
                    max_time_per_player: Optional[int] = None,
                    start_time: int = 0) -> Game:
        timed = max_time_per_move is not None or max_time_per_player is not None
        config = GameConfig(timed=timed,
                            time_per_player=max_time_per_player,
                            time_per_move=max_time_per_move)
        return Game(GameFactory.create_board(board_type), config, start_time)
