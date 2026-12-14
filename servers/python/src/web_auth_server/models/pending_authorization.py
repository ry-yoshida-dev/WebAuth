"""Visit to the page of a provider that has not returned yet."""

from pydantic import BaseModel, ConfigDict


class PendingAuthorization(BaseModel):
    """Visit to the page of a provider that has not returned yet."""

    model_config = ConfigDict(frozen=True)

    provider_id: str
    """Identifier of the provider visited."""
    code_verifier: str
    """PKCE secret proving that the code is redeemed by whoever asked for it."""
    linking_account_id: str | None
    """User adding the external account, or None when signing in."""
