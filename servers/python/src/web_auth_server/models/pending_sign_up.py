"""Sign-up that still needs something from the user."""

from pydantic import BaseModel, ConfigDict

from .identity import Identity
from .pending_step import PendingStep


class PendingSignUp(BaseModel):
    """Sign-up, or first sign-in through a provider, that still needs something from the user."""

    model_config = ConfigDict(frozen=True)

    step: PendingStep
    """What is needed next."""
    email: str
    """Email address, or an empty string while none is known."""
    password_hash: str | None = None
    """Hash of the password chosen, when signing up with one."""
    identity: Identity | None = None
    """External account, when coming from a provider."""
    code_hash: str | None = None
    """Hash of the code sent, or None when no code can be accepted."""
