"""
User - the person behind a Player, with contact details.

the product manager wants players
to "feel more engaged":
  1. email the user who WINS a game;
  2. email a user who comes back after a long time (10 days): a "welcome back" message.

"is active after" belongs to the User (it is about the user's own data:
last_active_time) - SRP. Times are injected for testability.
"""
from dataclasses import dataclass


DAY_MS = 24 * 60 * 60 * 1000


@dataclass
class User:
    id: str
    name: str
    email: str
    phone: str = ""
    country: str = "IN"
    last_active_time: int = 0          # ms

    def is_inactive_for(self, threshold_ms: int, now: int) -> bool:
        """True if the user has had no activity for longer than threshold."""
        return now - self.last_active_time > threshold_ms
