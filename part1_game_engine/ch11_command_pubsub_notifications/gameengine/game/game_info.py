"""
GameInfo + Builder. Chapter 7: has_fork/player fields replaced by a single
Optional[Fork] (see fork.py). has_fork stays available as a derived property
so old callers keep working (backward compatible change).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .fork import Fork


@dataclass(frozen=True)
class GameInfo:
    is_over: bool
    winner: Optional[str]
    fork: Optional[Fork]
    number_of_moves: int

    @property
    def has_fork(self) -> bool:
        return self.fork is not None


class GameInfoBuilder:
    def __init__(self) -> None:
        self._is_over = False
        self._winner: Optional[str] = None
        self._fork: Optional[Fork] = None
        self._number_of_moves = 0

    def is_over(self, value: bool) -> "GameInfoBuilder":
        self._is_over = value
        return self

    def winner(self, value: Optional[str]) -> "GameInfoBuilder":
        self._winner = value
        return self

    def fork(self, value: Optional[Fork]) -> "GameInfoBuilder":
        self._fork = value
        return self

    def number_of_moves(self, value: int) -> "GameInfoBuilder":
        self._number_of_moves = value
        return self

    def build(self) -> GameInfo:
        return GameInfo(self._is_over, self._winner, self._fork, self._number_of_moves)
