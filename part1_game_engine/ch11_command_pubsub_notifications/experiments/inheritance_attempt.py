"""
The REJECTED inheritance design for notification commands
, kept to show why it fails.

Also the intermediate COMMAND + BUILDER design for email notifications - correct at that point, before the event bus made the
builders single-argument.

Read the comments; run experiments/test_inheritance_attempt.py.
"""
from typing import Optional


class User:
    def __init__(self, name: str) -> None:
        self.name = name


# ---------------------------------------------------------------------------
# Base command + base builder (inheritance)
# ---------------------------------------------------------------------------
class NotificationCommand:
    def __init__(self, receiver: User, message: str) -> None:
        self.receiver = receiver
        self.message = message


class EmailCommand(NotificationCommand):
    def __init__(self, receiver: User, message: str, link: Optional[str]) -> None:
        super().__init__(receiver, message)
        self.link = link


class SMSCommand(NotificationCommand):
    pass


class NotificationBuilder:
    """A base builder to share user()/message() between channels."""

    def __init__(self) -> None:
        self._user: Optional[User] = None
        self._message = ""

    def user(self, user: User) -> "NotificationBuilder":
        self._user = user
        return self

    def message(self, message: str) -> "NotificationBuilder":
        self._message = message
        return self

    def build(self) -> NotificationCommand:
        # THE PROBLEM: a generic builder can only promise the BASE type.
        return NotificationCommand(self._user, self._message)


class EmailService:
    def execute(self, command: EmailCommand) -> str:
        # Needs EmailCommand-only data.
        return f"mail {command.receiver.name}: {command.message} {command.link}"


# The broken call site:
#
#   EmailService().execute(NotificationBuilder().user(u).message("hi").build())
#
# build() returned a NotificationCommand: there is no `.link` -> AttributeError
# at runtime (a compile error in Java). The "fixes" this series rejects:
#   1. cast: `cast(EmailCommand, builder.build())`  - unchecked; change the
#      builder and nothing warns you until production.
#   2. build_email() / build_sms() on the base builder - edit the base class
#      for every new channel (violates open-closed).
# Conclusion: A generic class cannot hand out specific types. -> composition (see gameengine/commands/commands.py).
