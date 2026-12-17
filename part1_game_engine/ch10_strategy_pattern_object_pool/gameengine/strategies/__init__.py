"""strategies - interchangeable move-finding algorithms (chapter 10)."""
from .strategy import Strategy
from .strategies import BasicStrategy, OptimalStrategy, SmartStrategy
from .strategy_factory import StrategyFactory

__all__ = ["Strategy", "BasicStrategy", "SmartStrategy", "OptimalStrategy", "StrategyFactory"]
