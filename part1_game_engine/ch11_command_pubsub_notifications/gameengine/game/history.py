"""
History - the MEMENTO design pattern.

Requirement: "every game [should] record the history of moves" and players
should be able to undo.

Memento = keep a list of SNAPSHOTS of an object's state, one per update, so
you can look back at (or restore) how the object used to look. Note what we
store: the STATE after each move, not the moves to reverse. Undoing a chess
promotion or a check by "reversing a move" cascades; restoring a snapshot
never does.

Version 1 in this chapter stored whole Board objects ("a list of boards").
Problem: "a board storing another board, which has its own history object
and so on, is quite heavy" -> so the Proxy and Flyweight patterns:

Version 2 (this file) stores a COMPACT REPRESENTATION of each board (a
9-character string like "X.O.X...."), and rebuilds a real board only when
someone asks for one.

FLYWEIGHT: identical positions share ONE string object. Python strings are
immutable, so sharing is safe. `_pool` is the flyweight factory: the first
time a representation is seen we keep it; later identical ones reuse it.
(It matters when many games are stored, e.g. a server keeping thousands of
histories that start from the same openings.)

The internals of history can change while its public API stays the same. Callers only use add(), get(), undo(), len().
"""
from typing import Callable, Dict, List

from .board import CellBoard


class History:
    _pool: Dict[str, str] = {}          # flyweight factory shared by all histories

    def __init__(self, from_representation: Callable[[str], CellBoard]) -> None:
        # How to turn a representation back into a board is injected by the
        # board type (dependency inversion: History knows no concrete board).
        self._from_representation = from_representation
        self._snapshots: List[str] = []

    @classmethod
    def _flyweight(cls, representation: str) -> str:
        return cls._pool.setdefault(representation, representation)

    # ------------------------------------------------------------ public API
    def add(self, board: CellBoard) -> None:
        self._snapshots.append(self._flyweight(board.representation()))

    def get(self, index: int) -> CellBoard:
        """The board as it was after snapshot `index` (0 = first snapshot)."""
        return self._from_representation(self._snapshots[index])

    def undo(self) -> CellBoard:
        """Drop the latest snapshot and return the board before it."""
        if len(self._snapshots) < 2:
            raise ValueError("nothing to undo")
        self._snapshots.pop()
        return self.get(-1)

    def __len__(self) -> int:
        return len(self._snapshots)
