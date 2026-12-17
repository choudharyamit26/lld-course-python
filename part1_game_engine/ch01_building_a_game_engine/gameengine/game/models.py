"""
Chapter 1 - the objects that "fell out" of the API signatures.

In this chapter, the author writes the API first:

    start(type)            -> Board
    move(board, player, m) -> None
    is_complete(board)     -> GameResult

and then creates whatever objects those signatures need: Board, Player, Move,
GameResult. That is this series' first habit: *let objects come from the APIs*.

Notice the deliberate smells we keep in this chapter (they are fixed later):

* Every model lives in ONE file. A file everyone is afraid to touch is a smell (fixed in chapter 2,
  where each object gets its own module).
* Player only stores a symbol string. Later chapters add behaviour.
* Move does NOT know which player made it - the player is passed separately
  to GameEngine.move(). Chapter 2 moves the player into the Move (SRP: data lives with the object it describes).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


class Board:
    """
    Abstract idea of a place where pieces move in a turn-based game.

    In chapter 1 Board is an empty base class. The concrete TicTacToeBoard
    holds the actual data. Having a base class is the only nod to
    extensibility in this first version (chess / go could extend it later).
    """


@dataclass(frozen=True)
class Cell:
    """A coordinate on a grid board. Frozen => immutable and hashable."""
    row: int
    col: int


@dataclass
class Player:
    """
    A participant in the game.

    For tic-tac-toe a player is fully described by the symbol they place
    ("X" or "O"). We keep it a class (and not a bare string) because the
    requirements will grow: timers, ids, emails... all arrive in later chapters.
    """
    symbol: str

    def flip(self) -> "Player":
        """Return the opponent. Handy in the main loop and the AI."""
        return Player("O" if self.symbol == "X" else "X")


@dataclass
class Move:
    """
    A move is "put a symbol into this cell".

    SMELL (on purpose): the move does not know who is making it. The engine's
    move() function therefore needs both a Player and a Move argument.
    """
    cell: Cell


@dataclass
class GameResult:
    """
    This chapter explains why a boolean is not enough for is_complete():
    A bool only says complete or incomplete; callers also want to know who won, or whether it was a draw.

    So the answer is an object with two fields.

    is_over : has the game finished (win or draw)?
    winner  : the symbol of the winner, "-" for a draw, None while running.
    """
    is_over: bool
    winner: Optional[str]
