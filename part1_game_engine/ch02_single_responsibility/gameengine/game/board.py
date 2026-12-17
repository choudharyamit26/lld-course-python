"""
Board is now an ABSTRACT class with an abstract move().

From this chapter: every turn based game has moves, but a chess move is very different from a tic-tac-toe move, and a go move from both. So move() belongs on Board, but only as an abstract idea - each
concrete board decides what a move means.

In Python we express "abstract" with abc.ABC + @abstractmethod. Trying to
instantiate Board() directly raises TypeError, exactly like Java.
"""
from abc import ABC, abstractmethod

from .move import Move


class Board(ABC):
    @abstractmethod
    def move(self, move: Move) -> None:
        """Apply a move to this board (game specific)."""
