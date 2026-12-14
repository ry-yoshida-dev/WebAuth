"""Request body: a reset link and the new password."""

from pydantic import BaseModel, Field


class ResetRequest(BaseModel):
    """The token of a reset link and the new password."""

    token: str = Field(max_length=1000)
    password: str = Field(max_length=1000)
