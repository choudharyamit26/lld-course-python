"""
EmailService and SMSService - they only DO the action.

Each exposes execute(command) for its own command type. It does not decide whether to send, nor which parameters to fill in: it receives everything it needs and just sends.

The real sending is mocked (stored in `sent`) - mocked, since real delivery is not the point.

on_event() adapts the service to the event bus: it turns an Event into the
right command and executes it. Subscribing is one line:
    bus.subscribe(email_service.on_event, EventType.WIN)
"""
from typing import List

from gameengine.commands import EmailCommand, SMSCommand
from gameengine.events import Event


class EmailService:
    def __init__(self) -> None:
        self.sent: List[EmailCommand] = []

    def execute(self, command: EmailCommand) -> None:
        self._send_email(command)

    def _send_email(self, command: EmailCommand) -> None:   # private: the "how"
        self.sent.append(command)

    def on_event(self, event: Event) -> None:
        self.execute(EmailCommand(event))


class SMSService:
    def __init__(self) -> None:
        self.sent: List[SMSCommand] = []

    def execute(self, command: SMSCommand) -> None:
        self.sent.append(command)

    def on_event(self, event: Event) -> None:
        self.execute(SMSCommand(event))
