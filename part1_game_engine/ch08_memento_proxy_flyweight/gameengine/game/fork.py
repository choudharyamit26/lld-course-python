"""
Fork - "Extract the variables that travel together into one object."

The first ForkPlacement code had three loose variables: has_fork, fork_cell,
fork_player, "being set all the time". This chapter: "three of these things,
which cell is the fork, whether there's a fork or not and which player has
the fork, should probably be moved into a single object."

    fork is None          -> there is no fork  (has_fork == False)
    Fork(player, cell)    -> `player` creates a fork by playing `cell`

A fork cell: after `player` plays it, whatever the opponent replies, the
player can still win on the next move.
"""
from dataclasses import dataclass

from .cell import Cell
from .player import Player


@dataclass(frozen=True)
class Fork:
    player: Player
    cell: Cell
