"""How emails leave the server."""

from abc import ABC, abstractmethod


class EmailSender(ABC):
    """How emails leave the server."""

    @abstractmethod
    def send(self, recipient: str, subject: str, body: str) -> None:
        """Send a plain text email.

        Parameters
        ----------
        recipient : str
            Address to send to.
        subject : str
            Subject line.
        body : str
            Plain text.

        Raises
        ------
        EmailDeliveryError
            If the email could not be handed over.
        """
