import re
from typing import override

from web_auth_server import EmailDeliveryError, EmailSender


class FakeEmailSender(EmailSender):
    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []
        self.is_broken: bool = False

    @override
    def send(self, recipient: str, subject: str, body: str) -> None:
        if self.is_broken:
            raise EmailDeliveryError
        self.sent.append((recipient, subject, body))

    @property
    def last_code(self) -> str:
        return self._find(r"\d{6}")

    @property
    def last_reset_token(self) -> str:
        return self._find(r"(?<=#reset_token=)\S+")

    def _find(self, pattern: str) -> str:
        found = re.search(pattern, self.sent[-1][2])
        assert found is not None
        return found.group()
