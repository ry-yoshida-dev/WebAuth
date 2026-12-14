"""Account of a user at an external provider."""

from pydantic import BaseModel, ConfigDict


class Identity(BaseModel):
    """Account of a user at an external provider."""

    model_config = ConfigDict(frozen=True)

    provider_id: str
    """Identifier of the provider."""
    subject: str
    """Identifier the provider gives the user, which never changes."""
    label: str
    """Name shown to the user, such as a handle or an email address."""
