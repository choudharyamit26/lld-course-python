"""
Commands - the COMMAND pattern + COMPOSITION over inheritance.

1) WHY A COMMAND
   EmailService.send_email(user, message) works for two emails. With
   hundreds of email types you need links, images, templates, deferred
   sends... One small change to a many-parameter function ripples through the code base. So the many parameters are
   wrapped in ONE object - a command - and the service exposes one method:

        email_service.execute(command)

   Separation of concerns:
     * INVOKING the action  -> where the event happens (game code / bus)
     * HOW to do the action -> the command (what to send, to whom)
     * DOING the action     -> the service (just sends)
   Business logic such as "Indians get an India link" lives in command
   creation, not in game code and not in the email service.
   CQRS (Command Query Responsibility Segregation) takes its name from this.

2) INHERITANCE FAILS
   Adding SMS, this series made NotificationCommand the base of EmailCommand
   and SMSCommand, with a base builder. But the base builder's build() can
   only return the BASE type, while EmailService needs an EmailCommand. The
   options were a typecast (unchecked - LSP smell) or build_email()/
   build_sms() methods on the base (edit the base for every channel). See
   experiments/inheritance_attempt.py. A generic class cannot hand out specific types.

3) COMPOSITION WORKS
   Common state goes into NotificationDetails, which every command HAS.
   Each command keeps its own specific fields (only email has a link) and
   the type checker knows exactly which command each service gets.

4) THE BUILDERS WENT AWAY
   With the event bus, each command is created from ONE Event object. A builder for a single argument and a single way to build is an anti-pattern. -> plain constructors.

5) NO SURPRISING NESTED CALLS
   Callers write command.receiver, not command.details.receiver. The
   command ENCAPSULATES its details so a new developer never needs to look inside the command object.
"""
from dataclasses import dataclass
from typing import Optional

from gameengine.events import Event
from gameengine.user import User


@dataclass(frozen=True)
class NotificationDetails:
    """Shared state of every notification (composition, not a base class)."""
    receiver: User
    message: str


class EmailCommand:
    TEMPLATE = "Hello {name},\n{message}\n{link}"

    def __init__(self, event: Event) -> None:
        self.details = NotificationDetails(event.user, event.message)
        self.link: Optional[str] = event.link
        # Business logic of building the email lives HERE (per-country link).
        if self.link and event.user.country == "US":
            self.link = self.link.replace("/in/", "/us/")

    # Encapsulated access - no command.details.receiver chains for callers.
    @property
    def receiver(self) -> User:
        return self.details.receiver

    @property
    def message(self) -> str:
        return self.details.message

    def render(self) -> str:
        return self.TEMPLATE.format(name=self.receiver.name, message=self.message,
                                    link=self.link or "").strip()


class SMSCommand:
    MAX_LENGTH = 160            # "the last mile": SMS must be short

    def __init__(self, event: Event) -> None:
        self.details = NotificationDetails(event.user, event.message)
        # no link field: the type itself says SMS has no link

    @property
    def receiver(self) -> User:
        return self.details.receiver

    @property
    def message(self) -> str:
        return self.details.message[: self.MAX_LENGTH]
