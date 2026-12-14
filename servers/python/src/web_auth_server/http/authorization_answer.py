"""Answer: the page of a provider."""

from pydantic import BaseModel


class AuthorizationAnswer(BaseModel):
    """Address of the provider's page the browser must open."""

    authorization_url: str
