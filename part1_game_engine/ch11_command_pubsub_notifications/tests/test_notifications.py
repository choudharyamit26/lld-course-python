"""
Chapter 11 tests: command pattern, composition, publisher/subscriber.
"""
import unittest

from gameengine.api.game_events import GameEvents
from gameengine.commands import EmailCommand, SMSCommand
from gameengine.events import Event, EventBus, EventType
from gameengine.factories import GameFactory
from gameengine.game import Cell, Move, Player
from gameengine.services import EmailService, SMSService
from gameengine.user import DAY_MS, User

X, O = Player("X"), Player("O")


def win_for_x(game):
    t = 0
    for (r, c), p in [((0, 0), X), ((1, 0), O), ((0, 1), X), ((1, 1), O), ((0, 2), X)]:
        t += 1000
        game.move(Move(Cell.get_cell(r, c), p), t)


class CommandTest(unittest.TestCase):
    def test_email_command_encapsulates_details(self):
        user = User("u1", "Asha", "asha@example.com")
        cmd = EmailCommand(Event(user, "You won", "https://x.com/in/a", EventType.WIN))
        self.assertIs(cmd.receiver, user)            # no cmd.details.receiver chains
        self.assertIn("Hello Asha", cmd.render())

    def test_business_logic_lives_in_command_creation(self):
        us_user = User("u2", "Bob", "bob@example.com", country="US")
        cmd = EmailCommand(Event(us_user, "You won", "https://x.com/in/a", EventType.WIN))
        self.assertEqual(cmd.link, "https://x.com/us/a")

    def test_sms_is_short_and_has_no_link(self):
        cmd = SMSCommand(Event(User("u", "A", "a@a"), "x" * 500, "link", EventType.WIN))
        self.assertEqual(len(cmd.message), SMSCommand.MAX_LENGTH)
        self.assertFalse(hasattr(cmd, "link"))


class PubSubTest(unittest.TestCase):
    def setUp(self):
        self.bus = EventBus()
        self.email, self.sms = EmailService(), SMSService()
        self.bus.subscribe(self.email.on_event)                      # every event
        self.bus.subscribe(self.sms.on_event, EventType.WIN)         # wins only
        self.events = GameEvents(self.bus)
        self.alice = User("u1", "Alice", "alice@example.com")
        self.bob = User("u2", "Bob", "bob@example.com")

    def test_win_notifies_every_subscriber(self):
        game = GameFactory.create_game()
        win_for_x(game)
        self.events.on_game_over(game, {"X": self.alice, "O": self.bob})
        self.assertEqual([c.receiver for c in self.email.sent], [self.alice])
        self.assertEqual([c.receiver for c in self.sms.sent], [self.alice])

    def test_comeback_after_ten_days(self):
        self.alice.last_active_time = 0
        self.events.on_game_started(self.alice, now=11 * DAY_MS)
        self.assertEqual(self.email.sent[0].message, "We are glad you are back!")
        self.assertEqual(self.sms.sent, [])                          # sms only wants wins
        self.events.on_game_started(self.alice, now=11 * DAY_MS + 1)  # active again
        self.assertEqual(len(self.email.sent), 1)

    def test_new_subscriber_is_one_line(self):
        in_app = []
        self.bus.subscribe(in_app.append)                            # in-app notifications
        self.bus.publish(Event(self.bob, "hi", None, EventType.ACTIVITY))
        self.assertEqual(len(in_app), 1)


if __name__ == "__main__":
    unittest.main()
