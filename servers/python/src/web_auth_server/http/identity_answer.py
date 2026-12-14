"""Answer: an external account."""

from typing import Self

from pydantic import BaseModel

from ..models import Identity


class IdentityAnswer(BaseModel):
    """External account, as shown to its user."""

    provider_id: str
    label: str

    @classmethod
    def from_identity(cls, identity: Identity) -> Self:
        """Leave out what the browser does not need."""
        return cls(provider_id=identity.provider_id, label=identity.label)
