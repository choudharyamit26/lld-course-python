"""
Board and CellBoard - INTERFACE SEGREGATION.

This series revisits chapter 6. Refusing get_symbol() on Board because some future board might not have cells was a weak argument - a sign of over-engineering. Meanwhile
the rules were full of generics because they could not rely on cells.

The better move: SPLIT the interface by capability.

    Board       move(), copy(), get_rules()    <- ALL boards (even hexagonal,
                                                  circular ones)
    CellBoard   + get_symbol(), empty_cells()  <- only boards made of cells
                                                  (tic-tac-toe, chess, sudoku...)

Some responsibilities belong to particular kinds of classes; generic ones belong to all of them.

Now rules and AI placements can depend on CellBoard and use get_symbol()
freely, while Board stays small and honest (LSP still holds: nobody is
forced to implement a method they can't support).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Iterator, Optional

from .cell import Cell
from .move import Move

if TYPE_CHECKING:
    from .rule import RuleSet


class Prototype(ABC):
    @abstractmethod
    def copy(self) -> "Prototype":
        ...


class Board(Prototype):
    """What EVERY board can do."""

    @abstractmethod
    def move(self, move: Move) -> None: ...

    @abstractmethod
    def copy(self) -> "Board": ...

    @abstractmethod
    def get_rules(self) -> "RuleSet": ...


class CellBoard(Board):
    """What boards made of cells can ALSO do (a segregated sub-interface)."""

    @abstractmethod
    def get_symbol(self, row: int, col: int) -> Optional[str]: ...

    @abstractmethod
    def empty_cells(self) -> Iterator[Cell]: ...

    @abstractmethod
    def move_count(self) -> int: ...

    @abstractmethod
    def copy(self) -> "CellBoard": ...

    @abstractmethod
    def representation(self) -> str:
        """Compact, immutable snapshot of the position (chapter 8: used by
        History/Memento and BoardProxy instead of full board objects)."""
