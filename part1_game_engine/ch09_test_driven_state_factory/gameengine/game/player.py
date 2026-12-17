"""A participant, described by the symbol they play."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Player:
    symbol: str

    def flip(self) -> "Player":
        """The opponent in a two player game."""
        return Player("O" if self.symbol == "X" else "X")
