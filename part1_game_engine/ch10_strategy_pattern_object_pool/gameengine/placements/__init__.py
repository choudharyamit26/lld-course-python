"""
placements - the chain of responsibility for the smart AI (chapter 7).
"""
from .placement import Placement
from .tactics import (CenterPlacement, CornerPlacement, DefensivePlacement,
                      ForkPlacement, OffensivePlacement, configure)

__all__ = ["Placement", "OffensivePlacement", "DefensivePlacement", "ForkPlacement",
           "CenterPlacement", "CornerPlacement", "configure"]
