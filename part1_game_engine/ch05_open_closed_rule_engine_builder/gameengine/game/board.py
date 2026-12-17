"""
Board now also implements the PROTOTYPE design pattern via copy().

Why?
The smart AI wants to ask "what happens if I play here?" without changing the
real game. Two options were compared:

  Option 1 - undo():  make the move on the real board, check, then undo it.
     + one object, also gives you history for free
     - not safe if several threads/players touch the board at the same time
       (someone moves while you are "undoing")
     - some undos are hard: in chess undoing a promotion or a check cascades

  Option 2 - copy():  copy the board, play on the copy, throw it away.  <- chosen
     + every explorer has its own copy => safe to run concurrently
     + very simple to implement
     - costs memory (we come back to this in chapter 8)

The PROTOTYPE pattern: the object itself knows how to clone itself, because
only it knows which parts must be deep-copied. Callers just say board.copy().
"""
from abc import ABC, abstractmethod

from .move import Move


class Prototype(ABC):
    """Anything that can produce an independent copy of itself."""

    @abstractmethod
    def copy(self) -> "Prototype":
        ...


class Board(Prototype):
    @abstractmethod
    def move(self, move: Move) -> None:
        """Apply a move to this board (game specific)."""

    @abstractmethod
    def copy(self) -> "Board":
        """Return a deep, independent copy of this board."""
