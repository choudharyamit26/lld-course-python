"""
Domain objects. Chapter 8 adds History (memento + flyweight) and BoardProxy (proxy).
"""
from .board import Board, CellBoard, Prototype
from .cell import Cell
from .player import Player
from .move import Move
from .game_state import GameState
from .rule import Rule, RuleSet
from .fork import Fork
from .game_info import GameInfo, GameInfoBuilder
from .game_config import GameConfig
from .history import History
from .board_proxy import BoardProxy
from .game import Game

__all__ = ["Board", "CellBoard", "Prototype", "Cell", "Player", "Move",
           "GameState", "Rule", "RuleSet", "Fork", "GameInfo", "GameInfoBuilder",
           "GameConfig", "Game", "History", "BoardProxy"]
