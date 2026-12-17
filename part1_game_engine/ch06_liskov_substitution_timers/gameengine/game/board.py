"""
Board - chapter 6: each board declares its own rules (get_rules()).

THE LISKOV SUBSTITUTION DECISION
A subclass must support every behaviour of its parent class.

The rules for tic-tac-toe need get_symbol(row, col). It's tempting to add
get_symbol() to the base Board so a generic RuleEngine can call it. But: chess may not have a get-symbol notion, a hexagonal board may not have a get
symbol state, but it'll be forced because the overall board has get."
A ChessBoard forced to implement get_symbol() would raise
NotImplementedError - a subclass that can't do what its parent promises.
Any code holding a `Board` could then blow up depending on which board it
got. That violates LSP.

So Board only promises what EVERY board can do:
    move(), copy(), get_rules()
and get_symbol() stays on TicTacToeBoard. Because the board builds its own
rule set, the rules are allowed to know the concrete board type.

Bonus: the string-keyed rule_map in the RuleEngine disappears.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from .move import Move

if TYPE_CHECKING:            # avoid a circular import at runtime
    from .rule import RuleSet


class Prototype(ABC):
    @abstractmethod
    def copy(self) -> "Prototype":
        ...


class Board(Prototype):
    @abstractmethod
    def move(self, move: Move) -> None:
        """Apply a move (game specific)."""

    @abstractmethod
    def copy(self) -> "Board":
        """Deep, independent copy (Prototype)."""

    @abstractmethod
    def get_rules(self) -> "RuleSet":
        """The rules of THIS kind of board. The RuleEngine just runs them."""
