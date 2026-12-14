"""Emails sent through an SMTP server."""

import smtplib
import ssl
from dataclasses import dataclass, field
from email.message import EmailMessage
from typing import override

from ..email_delivery_error import EmailDeliveryError
from ..email_sender import EmailSender


@dataclass(frozen=True)
class SmtpEmailSender(EmailSender):
    """Sends emails through an SMTP server, over a connection encrypted with STARTTLS.

    Parameters
    ----------
    host : str
        Name of the SMTP server.
    username : str
        Name to sign in to the server with.
    password : str
        Password to sign in to the server with.
    sender : str
        Address the emails come from.
    port : int
        Port of the server.
    timeout_seconds : float
        Time allowed for each step of the delivery.
    """

    host: str
    username: str
    password: str = field(repr=False)
    sender: str
    port: int = 587
    timeout_seconds: float = 10.0

    @override
    def send(self, recipient: str, subject: str, body: str) -> None:
        message: EmailMessage = EmailMessage()
        message["From"] = self.sender
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)
        try:
            with smtplib.SMTP(self.host, self.port, timeout=self.timeout_seconds) as connection:
                connection.starttls(context=ssl.create_default_context())
                connection.login(self.username, self.password)
                connection.send_message(message)
        except (OSError, smtplib.SMTPException) as error:
            raise EmailDeliveryError from error
