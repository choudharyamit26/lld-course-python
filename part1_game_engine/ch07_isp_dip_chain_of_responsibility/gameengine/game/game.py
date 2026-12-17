"""
Game - a Board plus how the game was configured, plus the clocks.

* Every move carries a timestamp. Timed or not, the caller just sends the timestamp; the game decides whether it matters.
* Time taken = timestamp - last move timestamp.
* Don't keep a separate variable per player (one variable per player would not scale); keep a collection keyed by player.
* The board has no idea that timed games exist. We added a feature by adding a class that
  USES Board (composition), not by modifying or extending Board.

Timestamps are passed IN (milliseconds). Never read the system clock inside
game logic: tests must be able to control time (inject the time instead of reading the system clock).

Known smell kept from this chapter: the nested if-conditions in move(). The
series points at them as the place where bugs tend to creep in - chapter 10's
tests find exactly such a bug.
"""
from typing import Dict, Optional

from .board import Board
from .game_config import GameConfig
from .move import Move


class Game:
    def __init__(self, board: Board, config: GameConfig, start_time: int = 0) -> None:
        self.board = board
        self.config = config
        self.last_move_time = start_time
        self.time_used: Dict[str, int] = {}      # player symbol -> ms used
        self.timed_out_player: Optional[str] = None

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

        self.board.move(move)          # the board never hears about time
        self.last_move_time = timestamp
