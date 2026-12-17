"""
utils - shared helpers.

the offensive and defensive
placements contained the same "try every empty cell on a copy and see if it
wins" code. The fix: identify the duplication and move it into a shared utils module.
"""
from .board_utils import can_win_in_one, find_winning_cell

__all__ = ["find_winning_cell", "can_win_in_one"]
