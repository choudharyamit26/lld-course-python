"""
GameInfo + the BUILDER design pattern.

Why GameInfo?
The product manager wants the engine to REPORT forks. Is a fork the AI's job?
No: "artificial intelligence can tell you what move to make, but whether
something is objectively a fork or not should be there in the rule engine."
GameState only says over/winner, so a richer object, GameInfo, is returned by
a new RuleEngine.get_info().

Why a builder?
Step 1: GameInfo(game_state, has_fork, player) - it WRAPS GameState. Wrapping
  again and again makes an onion: ever thicker, with the innermost object hard to reach. So GameInfo now
  copies the fields it needs (is_over, winner) instead of nesting GameState.
Step 2: Optional fields. Some callers don't have a player, some don't have a
  number of moves. In Java you'd add a constructor per combination: every new
  optional field DOUBLES the constructors (telescoping constructors).
Step 3: Builder - one setter per field, then build(). Adding a field means
  only one new builder method is needed. Old callers keep
  working: open for extension, closed for modification.

PYTHON NOTE
Python's keyword arguments with defaults already solve telescoping
constructors (GameInfo(is_over=True, winner="X")). The builder is still worth
knowing: it gives validation in build(), fluent step-by-step creation, and it
is what interviewers expect to hear. Use it when construction has logic.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .player import Player


@dataclass(frozen=True)
class GameInfo:
    is_over: bool
    winner: Optional[str]
    has_fork: bool
    player: Optional[Player]          # who has the fork, if any
    number_of_moves: int


class GameInfoBuilder:
    """Fluent builder: each setter returns self so calls can be chained."""

    def __init__(self) -> None:
        self._is_over = False
        self._winner: Optional[str] = None
        self._has_fork = False
        self._player: Optional[Player] = None
        self._number_of_moves = 0

    def is_over(self, value: bool) -> "GameInfoBuilder":
        self._is_over = value
        return self

    def winner(self, value: Optional[str]) -> "GameInfoBuilder":
        self._winner = value
        return self

    def has_fork(self, value: bool) -> "GameInfoBuilder":
        self._has_fork = value
        return self

    def player(self, value: Optional[Player]) -> "GameInfoBuilder":
        self._player = value
        return self

    def number_of_moves(self, value: int) -> "GameInfoBuilder":
        self._number_of_moves = value
        return self

    def build(self) -> GameInfo:
        # A builder is the natural place for cross-field validation.
        if self._has_fork and self._player is None:
            raise ValueError("a fork must say which player has it")
        return GameInfo(self._is_over, self._winner, self._has_fork,
                        self._player, self._number_of_moves)
