"""
Chapter 11 - the final game: timed game via GameFactory, AI via strategies,
notifications via the event bus.

    python main.py           # play X against the AI (30 s per move)
    python main.py --demo    # AI vs AI, prints the notifications sent
"""
import sys
import time

from gameengine.api.ai_engine import AIEngine
from gameengine.api.game_events import GameEvents
from gameengine.events import EventBus, EventType
from gameengine.factories import GameFactory
from gameengine.game import Cell, Move, Player
from gameengine.services import EmailService, SMSService
from gameengine.user import DAY_MS, User


def main(demo: bool = False) -> None:
    bus = EventBus()
    email, sms = EmailService(), SMSService()
    bus.subscribe(email.on_event)
    bus.subscribe(sms.on_event, EventType.WIN)

    now_ms = lambda: int(time.time() * 1000)
    start = now_ms()
    # Pretend you last played 11 days ago, so the comeback email fires.
    human_user = User("1", "You", "you@example.com", last_active_time=start - 11 * DAY_MS)
    bot_user = User("2", "Bot", "bot@example.com", last_active_time=start)
    events = GameEvents(bus)
    events.on_game_started(human_user, start)

    game = GameFactory.create_game(max_time_per_move=30_000, start_time=start)
    ai = AIEngine()
    current = Player("X")
    while game.winner is None:
        if current.symbol == "X" and not demo:
            print(game.board, "\n")
            try:
                r, c = (int(x) for x in input("Your move 'row col' (30 s): ").split())
            except ValueError:
                print("type two numbers 0-2, e.g. 1 2")
                continue
            move = Move(Cell.get_cell(r, c), current)
        else:
            move = ai.suggest_move(current, game.board)
        try:
            game.move(move, now_ms())
        except (ValueError, IndexError) as error:          # e.g. the cell is taken: ask again
            print(error)
            continue
        current = current.flip()

    print(game.board)
    print("Winner:", "draw" if game.winner == "-" else game.winner)
    events.on_game_over(game, {"X": human_user, "O": bot_user})
    for cmd in email.sent:
        print(f"[email -> {cmd.receiver.email}] {cmd.message}")
    for cmd in sms.sent:
        print(f"[sms   -> {cmd.receiver.name}] {cmd.message}")


if __name__ == "__main__":
    main(demo="--demo" in sys.argv)
