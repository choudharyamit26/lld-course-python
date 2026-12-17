"""
GameState (was GameResult in chapter 1).

Renamed because the RuleEngine now answers "what is the *state* of this board?"
via get_state(board), not just "is it complete?".
"""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class GameState:
    is_over: bool
    winner: Optional[str]   # "X" / "O", "-" for a draw, None while running
