"""Request body: the password of a registered user."""

from pydantic import BaseModel, Field


class PasswordRequest(BaseModel):
    """The password of a registered user."""

    password: str = Field(max_length=1000)
