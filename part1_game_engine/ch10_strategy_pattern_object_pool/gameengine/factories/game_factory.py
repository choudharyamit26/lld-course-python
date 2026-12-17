"""
GameFactory - chapter 10.

BUG 5 (caught by the timed tests): an absent limit must stay None, not
become 0. With 0, `time_taken <= 0` fails on the first move, so untimed
games "timed out" instantly. We now pass None straight through, and derive
`timed` from whether ANY limit was given.

The factory also wires the rule engine into the Game (so Game can detect a
winning move) - another detail callers no longer need to know. Tomorrow, checks such as whether a profile exists or whether a simultaneous game is already running can live in the factory itself.
"""
from typing import Optional

from gameengine.api.rule_engine import RuleEngine
from gameengine.boards.tic_tac_toe_board import TicTacToeBoard
from gameengine.game import CellBoard, Game, GameConfig


class GameFactory:
    @staticmethod
    def create_board(board_type: str) -> CellBoard:
        if board_type == "TicTacToe":
            return TicTacToeBoard()
        raise ValueError(f"unknown board type {board_type!r}")

    @staticmethod
    def create_config(max_time_per_move: Optional[int] = None,
                      max_time_per_player: Optional[int] = None) -> GameConfig:
        # Unit-testable on its own (test the factory separately from the game logic).
        timed = max_time_per_move is not None or max_time_per_player is not None
        return GameConfig(timed=timed, time_per_player=max_time_per_player,
                          time_per_move=max_time_per_move)

    @staticmethod
    def create_game(board_type: str = "TicTacToe",
                    max_time_per_move: Optional[int] = None,
                    max_time_per_player: Optional[int] = None,
                    start_time: int = 0) -> Game:
        return Game(GameFactory.create_board(board_type),
                    GameFactory.create_config(max_time_per_move, max_time_per_player),
                    start_time,
                    get_state=RuleEngine().get_state)
