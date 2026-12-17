"""
The STRATEGY design pattern.

A strategy is an interchangeable ALGORITHM behind a common interface. The
caller holds "a strategy" and calls it, without knowing which one it is.

How this series gets here:
* After the Game Factory, it asks: can the AI's choice of move also come
  from a factory? A factory returns OBJECTS, not functions, so the three
  methods get_basic_move / get_smart_move / get_optimal_move become three
  classes with one shared method.
* A factory that picks an algorithm is what the Strategy pattern describes.

When to use Strategy: when the input decides which algorithm to apply - here the board (move count) decides.
"""
from abc import ABC, abstractmethod

from gameengine.game import CellBoard, Move, Player


class Strategy(ABC):
    @abstractmethod
    def get_optimal_move(self, board: CellBoard, player: Player) -> Move:
        """The best move THIS algorithm can find."""
