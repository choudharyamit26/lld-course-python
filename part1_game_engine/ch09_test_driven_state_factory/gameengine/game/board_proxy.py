"""
BoardProxy - the PROXY design pattern.

A proxy can be used exactly like the original object. It implements the same interface (CellBoard) but holds only the
cheap representation, and builds the heavy real board at the LAST moment,
when a method actually needs it (lazy loading).

Common real-world proxies: database connections, remote objects, heavy
images - things you don't want to create until they're used.

This series' honest trade-off:
  + a proxy can be passed anywhere a Board is expected (same interface)
  - but then every method must be implemented/forwarded, and once you call
    move() the proxy holds a full board anyway.
  The simpler alternative it prefers for History: store the representation
  and give the board a constructor from it (TicTacToeBoard.from_representation).
  "This would in fact be even cleaner than the proxy design pattern."
So History uses representations directly; this class shows the pattern.
"""
from typing import Callable, Iterator, Optional

from .board import CellBoard
from .cell import Cell
from .move import Move


class BoardProxy(CellBoard):
    def __init__(self, representation: str,
                 factory: Callable[[str], CellBoard]) -> None:
        self._representation = representation
        self._factory = factory
        self._real: Optional[CellBoard] = None      # created lazily

    def _board(self) -> CellBoard:
        if self._real is None:
            self._real = self._factory(self._representation)
        return self._real

    @property
    def is_loaded(self) -> bool:
        return self._real is not None

    # Cheap: answered from the representation, no real board needed.
    def representation(self) -> str:
        return self._real.representation() if self._real else self._representation

    # Everything else is forwarded to the real board.
    def get_symbol(self, row: int, col: int) -> Optional[str]:
        return self._board().get_symbol(row, col)

    def empty_cells(self) -> Iterator[Cell]:
        return self._board().empty_cells()

    def move_count(self) -> int:
        return self._board().move_count()

    def move(self, move: Move) -> None:
        self._board().move(move)

    def copy(self) -> CellBoard:
        return self._board().copy()

    def get_rules(self):
        return self._board().get_rules()
