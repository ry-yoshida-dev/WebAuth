"""Answer: an external service users can sign in with."""

from pydantic import BaseModel


class ProviderAnswer(BaseModel):
    """External service, as its button needs it."""

    provider_id: str
    name: str
