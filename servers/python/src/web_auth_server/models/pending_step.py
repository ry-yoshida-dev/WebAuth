"""What is still needed to finish a sign-up."""

from enum import Enum


class PendingStep(Enum):
    """What is still needed to finish a sign-up."""

    COMPLETE_EMAIL = "complete_email"
    CONFIRM_LINK = "confirm_link"
    VERIFY_CODE = "verify_code"
