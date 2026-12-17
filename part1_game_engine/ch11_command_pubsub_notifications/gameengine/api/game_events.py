"""
GameEvents - the INVOKING side of notifications.

Game code only says WHAT HAPPENED by publishing an Event. It doesn't know
email or SMS exist. Compare with the first version from this chapter:

    if rule_engine.get_state(board).winner == human.symbol:
        email_service.send_email(user, "Congratulations on the win")
        sms_service.send_sms(user, "Congratulations on the win")   # copy-paste
"""
from typing import Dict

from gameengine.events import Event, EventBus, EventType
from gameengine.game import Game
from gameengine.user import DAY_MS, User


class GameEvents:
    COMEBACK_THRESHOLD_MS = 10 * DAY_MS          # "after 10 days"
    WIN_LINK = "https://example.com/in/leaderboard"

    def __init__(self, bus: EventBus) -> None:
        self.bus = bus

    def on_game_started(self, user: User, now: int) -> None:
        if user.is_inactive_for(self.COMEBACK_THRESHOLD_MS, now):
            self.bus.publish(Event(user, "We are glad you are back!", None, EventType.ACTIVITY))
        user.last_active_time = now

    def on_game_over(self, game: Game, users_by_symbol: Dict[str, User]) -> None:
        winner = users_by_symbol.get(game.winner or "")
        if winner is not None:
            self.bus.publish(Event(winner, "Congratulations on the win!",
                                   self.WIN_LINK, EventType.WIN))
