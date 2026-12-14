"""Screens a browser can be at."""

from enum import Enum


class StatusKind(Enum):
    """Where a browser is between signed out and signed in."""

    SIGNED_OUT = "signed_out"
    COMPLETE_EMAIL = "complete_email"
    CONFIRM_LINK = "confirm_link"
    VERIFY_CODE = "verify_code"
    SIGNED_IN = "signed_in"
