"""
Game - chapter 8 adds History (memento) and undo().

Every successful move records a snapshot. undo() restores the previous
snapshot: we restore STATE, we never try to reverse a move.

Who stores history? This chapter debates it: if the board clones itself for
outsiders while also storing its own history, you get boards holding boards
holding histories. Keeping History in Game (one history per game, the board
stays a pure position) avoids that.
"""
from typing import Callable, Dict, Optional

from .board import CellBoard
from .game_config import GameConfig
from .history import History
from .move import Move


class Game:
    def __init__(self, board: CellBoard, config: GameConfig, start_time: int = 0,
                 board_factory: Optional[Callable[[str], CellBoard]] = None) -> None:
        self.board = board
        self.config = config
        self.last_move_time = start_time
        self.time_used: Dict[str, int] = {}
        self.timed_out_player: Optional[str] = None
        factory = board_factory or type(board).from_representation
        self.history = History(factory)
        self.history.add(board)                 # snapshot 0 = starting position

    def move(self, move: Move, timestamp: int) -> None:
        if self.timed_out_player is not None:
            raise ValueError("game is over: a player ran out of time")
        symbol = move.player.symbol
        time_taken = timestamp - self.last_move_time

        if self.config.timed:
            used = self.time_used.get(symbol, 0) + time_taken
            if self.config.time_per_move is not None and time_taken > self.config.time_per_move:
                self.timed_out_player = symbol
                return
            if self.config.time_per_player is not None and used > self.config.time_per_player:
                self.timed_out_player = symbol
                return
            self.time_used[symbol] = used

        self.board.move(move)
        self.last_move_time = timestamp
        self.history.add(self.board)

    def undo(self) -> None:
        """Go back one move (memento restore)."""
        self.board = self.history.undo()
