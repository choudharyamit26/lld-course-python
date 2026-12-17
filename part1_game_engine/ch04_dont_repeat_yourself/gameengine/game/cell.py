"""A coordinate on a grid board (immutable value object)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Cell:
    row: int
    col: int
