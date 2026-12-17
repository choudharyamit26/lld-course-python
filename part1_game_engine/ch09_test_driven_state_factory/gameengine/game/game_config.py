"""
GameConfig - where do timer settings live?

Requirement: each player has a timer; if it runs out, they lose. Some games
also limit the time per move.

Candidates this series rejects:
  * Board   - a board describes the current state of the game. If time is
              infinite the board doesn't need it at all, and the SAME board
              should be playable in timed and untimed games.
  * GameState / RuleEngine - the rule engine tells you what can happen ON
              THE BOARD, not how the game was set up.

Inheritance was also considered: TimedGame(GameConfig) / LeisureGame(GameConfig).
But when a class's behaviour varies with its state or configuration, composition is the better fit. A timed
game is just a game WITH a timed configuration.

So: one Game class that HAS a GameConfig (composition).
"""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class GameConfig:
    timed: bool = False
    # Total time a player may use over the whole game (ms). None = unlimited.
    time_per_player: Optional[int] = None
    # Max time for a single move (ms). None = unlimited.
    time_per_move: Optional[int] = None
