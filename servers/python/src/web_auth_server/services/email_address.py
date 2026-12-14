"""Checking of email addresses."""

import re

from ..auth_error import AuthError
from ..auth_error_code import AuthErrorCode

_MAX_LENGTH: int = 254
# The pattern browsers use for <input type="email">, with at least one dot required in the domain.
_PATTERN: re.Pattern[str] = re.compile(
    r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+"
)


def is_email(text: str) -> bool:
    """Whether a text is an email address in the form it is stored in.

    Parameters
    ----------
    text : str
        The text.

    Returns
    -------
    bool
        True when it is.
    """
    return len(text) <= _MAX_LENGTH and _PATTERN.fullmatch(text) is not None


def parse_email(text: str) -> str:
    """Check an email address and bring it to the form it is stored in.

    Parameters
    ----------
    text : str
        Address as entered.

    Returns
    -------
    str
        Address without surrounding spaces, in lower case.

    Raises
    ------
    AuthError
        If it is not an email address.
    """
    email: str = text.strip().lower()
    if not is_email(email):
        raise AuthError(AuthErrorCode.INVALID_EMAIL)
    return email
