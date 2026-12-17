"""
The `game` package holds the plain objects of the domain.

Chapter 2 change: every object now has its own module (board.py, cell.py,
move.py, player.py, game_state.py) instead of one big models.py. A change to
Move no longer forces you to open (and maybe break) the file holding Board.

They are re-exported here so callers can write `from gameengine.game import Move`.
"""
from .board import Board
from .cell import Cell
from .player import Player
from .move import Move
from .game_state import GameState

__all__ = ["Board", "Cell", "Player", "Move", "GameState"]
