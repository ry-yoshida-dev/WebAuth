"""Request body: an email address and a password."""

from pydantic import BaseModel, Field


class CredentialsRequest(BaseModel):
    """An email address and a password."""

    email: str = Field(max_length=1000)
    password: str = Field(max_length=1000)
