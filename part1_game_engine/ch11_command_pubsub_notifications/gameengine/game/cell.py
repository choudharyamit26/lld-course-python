"""
Cell - chapter 10: OBJECT POOL + static initialisation
.

Every tic-tac-toe move used to create a brand new Cell(row, col), even
though there are only 9 distinct cells. An object pool hands out shared,
pre-made instances:

    Cell.get_cell(1, 1) is Cell.get_cell(1, 1)   # True - same object

Why this is SAFE: Cell is immutable (frozen dataclass). Never pool mutable
objects that callers might change - one caller's change would leak to all.

STATIC in Python: the pool is a class attribute (one per class, shared by
everybody - Java's `static` field) and get_cell is a classmethod (belongs
to the class, needs no instance - Java's `static` method).

Honest note: a cell is a very light object. The pool
saves little here; the point is to recognise the pattern for objects that
ARE expensive (DB connections, threads, buffers). Cell(r, c) still works,
so no caller is broken (backward compatible).
"""
from dataclasses import dataclass
from typing import ClassVar, Dict, Tuple


@dataclass(frozen=True)
class Cell:
    row: int
    col: int

    _pool: ClassVar[Dict[Tuple[int, int], "Cell"]] = {}

    @classmethod
    def get_cell(cls, row: int, col: int) -> "Cell":
        key = (row, col)
        cell = cls._pool.get(key)
        if cell is None:
            cell = cls._pool[key] = cls(row, col)
        return cell
