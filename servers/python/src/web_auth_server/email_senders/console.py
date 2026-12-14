"""Emails printed instead of sent."""

from typing import override

from ..email_sender import EmailSender


class ConsoleEmailSender(EmailSender):
    """Prints emails to the standard output, for development only: codes and reset links appear in the log."""

    @override
    def send(self, recipient: str, subject: str, body: str) -> None:
        print(f"To: {recipient}\nSubject: {subject}\n\n{body}\n", flush=True)
