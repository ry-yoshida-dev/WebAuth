"""Emails kept for the demo instead of being sent."""

from typing import override

from web_auth_server import EmailSender


class DemoOutbox(EmailSender):
    """Keeps emails so that the demo can show them instead of sending them."""

    def __init__(self) -> None:
        self.messages: list[dict[str, str]] = []

    @override
    def send(self, recipient: str, subject: str, body: str) -> None:
        self.messages.insert(0, {"recipient": recipient, "subject": subject, "body": body})
