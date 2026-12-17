"""
A Move now STORES the player who makes it.

Chapter 2, first SRP change: A move should carry the information about which player is making it.

Before:  engine.move(board, player, Move(cell))
After:   engine.move(board, Move(cell, player))

The API got simpler because the data now lives with the object it describes.
"""
from dataclasses import dataclass

from .cell import Cell
from .player import Player


@dataclass(frozen=True)
class Move:
    cell: Cell
    player: Player
