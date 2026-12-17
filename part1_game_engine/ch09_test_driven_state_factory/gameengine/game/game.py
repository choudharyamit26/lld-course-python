"""
Game - chapter 9 ("Writing Tests for Timed Games").

This chapter opens Game and finds it "painful to look at": many fields, the
timing logic duplicated in two nested branches, and an overloaded helper
whose behaviour depends on which argument you pass. And Game wasn't used
anywhere - so the first step is to WRITE A TEST AROUND IT, then refactor.

The duplication: both branches did "compare a current time with a limit".
  per-move limit:    time taken since last move  vs  max time per move
  per-player limit:  total time used by player   vs  max time per player
Same comparison, different inputs -> extract the inputs, call ONE function:
    _made_in_time(current_time, end_time)

(This series also discusses ternary vs if/else for choosing the inputs and
prefers the readable form: "With ternary operators... you have to keep
things in your mind hanging." We use a small list of (current, limit)
pairs, which also lets a game have BOTH limits at once.)

Game is now constructed through GameFactory (factories/game_factory.py):
its constructor takes many parameters that callers shouldn't have to know.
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
        self.history = History(board_factory or type(board).from_representation)
        self.history.add(board)

    @staticmethod
    def _made_in_time(current_time: int, end_time: Optional[int]) -> bool:
        return end_time is None or current_time <= end_time

    def move(self, move: Move, timestamp: int) -> None:
        if self.timed_out_player is not None:
            raise ValueError("game is over: a player ran out of time")
        symbol = move.player.symbol
        time_taken = timestamp - self.last_move_time
        used = self.time_used.get(symbol, 0) + time_taken

        if self.config.timed:
            checks = [(time_taken, self.config.time_per_move),
                      (used, self.config.time_per_player)]
            if not all(self._made_in_time(current, end) for current, end in checks):
                self.timed_out_player = symbol
                return

        self.time_used[symbol] = used
        self.board.move(move)
        self.last_move_time = timestamp
        self.history.add(self.board)

    def undo(self) -> None:
        self.board = self.history.undo()
