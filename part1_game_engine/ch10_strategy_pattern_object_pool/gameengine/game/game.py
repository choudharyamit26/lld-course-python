"""
Game - chapter 10: timed test cases and fixing five bugs in game logic and factories.

Game now owns its WINNER (set on timeout or by a winning move), like the
series' earlier version. The timed test cases exposed these bugs, all fixed below
and each pinned by a test in tests/test_timed_bugs.py:

BUG 1  Moves were still accepted after the winner was set.
       Fix: guard at the top of move(): no winner -> play, else reject.
BUG 2  The board move and the winner could be set twice in one call (two
       overlapping if-branches).  Fix: one decision - either the player
       timed out (winner = opponent, board untouched) OR the move is played.
BUG 3  After a winning move nobody set the winner.  Fix: after every played
       move, check the rules; if the game ended, the mover won ("-" = draw).
BUG 4  Defensive programming: a winning check must not overwrite a timeout
       winner. Fix: only check the rules if the winner is still unset.
BUG 5  (in the FACTORY) A missing time limit became 0 instead of None, so
       every untimed game timed out immediately. Fix lives in GameFactory.

This series' takeaway about these bugs: one test caught bugs in BOTH Game and
GameFactory, which means it wasn't a unit test. Test the factory first, then the game logic.
"""
from typing import Callable, Dict, Optional

from .board import CellBoard
from .game_config import GameConfig
from .game_state import GameState
from .history import History
from .move import Move
from .player import Player

GetState = Callable[[CellBoard], GameState]


class Game:
    def __init__(self, board: CellBoard, config: GameConfig, start_time: int = 0,
                 get_state: Optional[GetState] = None) -> None:
        self.board = board
        self.config = config
        self.last_move_time = start_time
        self.time_used: Dict[str, int] = {}
        self.winner: Optional[str] = None
        self._get_state = get_state          # injected rules (may be None in tests)
        self.history = History(type(board).from_representation)
        self.history.add(board)

    @staticmethod
    def _made_in_time(current_time: int, end_time: Optional[int]) -> bool:
        return end_time is None or current_time <= end_time

    def move(self, move: Move, timestamp: int) -> None:
        if self.winner is not None:                                   # BUG 1
            raise ValueError(f"game is over, winner: {self.winner}")
        symbol = move.player.symbol
        time_taken = timestamp - self.last_move_time
        used = self.time_used.get(symbol, 0) + time_taken

        timed_out = self.config.timed and not all(
            self._made_in_time(cur, end) for cur, end in
            [(time_taken, self.config.time_per_move), (used, self.config.time_per_player)])

        if timed_out:                                                 # BUG 2
            self.winner = Player(symbol).flip().symbol
            return

        self.time_used[symbol] = used
        self.board.move(move)
        self.last_move_time = timestamp
        self.history.add(self.board)

        if self.winner is None and self._get_state is not None:      # BUG 4
            state = self._get_state(self.board)                      # BUG 3
            if state.is_over:
                self.winner = state.winner

    def undo(self) -> None:
        self.board = self.history.undo()
        self.winner = None
