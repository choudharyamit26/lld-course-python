import unittest

from experiments.inheritance_attempt import EmailService, NotificationBuilder, User


class InheritanceAttemptTest(unittest.TestCase):
    def test_base_builder_cannot_feed_the_email_service(self):
        command = NotificationBuilder().user(User("Asha")).message("You won!").build()
        with self.assertRaises(AttributeError):     # no .link on the base type
            EmailService().execute(command)


if __name__ == "__main__":
    unittest.main()
