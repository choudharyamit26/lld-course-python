"""
Rule - one independent condition of the game.

get_state() was secretly a rule engine - it
checked a row win, a column win, a diagonal win, a reverse diagonal win and a
full board, one after the other. Listing the rules explicitly is better than burying them inside one function.

A Rule wraps a function  board -> GameState.
  * GameState(True, winner) means "this rule ends the game".
  * GameState(False, None)  means "this rule does not apply".

Because rules are DATA (objects in a list), the rule engine can add, remove
or reorder them without its own code changing. That is the Open-Closed
Principle. This series adds: rules could even come from a config file or a
database.

This series uses a generic Rule<T extends Board>. In Python the type
parameter is only documentation, so we keep a plain callable.
"""
from dataclasses import dataclass
from typing import Callable

from .board import Board
from .game_state import GameState


@dataclass(frozen=True)
class Rule:
    name: str                                  # for readability/debugging
    condition: Callable[[Board], GameState]

    def check(self, board: Board) -> GameState:
        return self.condition(board)
