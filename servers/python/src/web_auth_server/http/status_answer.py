"""Answer: where the browser is, sent after every change."""

from pydantic import BaseModel

from .identity_answer import IdentityAnswer
from .provider_answer import ProviderAnswer
from .status_kind import StatusKind


class StatusAnswer(BaseModel):
    """Where the browser is, and what its screens need."""

    kind: StatusKind
    providers: tuple[ProviderAnswer, ...]
    """Providers that can be used, in the order shown."""
    min_password_length: int
    email: str
    """Address of the user or the sign-up, empty when unknown."""
    identities: tuple[IdentityAnswer, ...]
    """External accounts linked, or the one being signed up with."""
    has_password: bool
