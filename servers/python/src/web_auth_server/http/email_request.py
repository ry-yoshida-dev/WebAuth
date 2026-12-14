"""Request body: an email address."""

from pydantic import BaseModel, Field


class EmailRequest(BaseModel):
    """An email address."""

    email: str = Field(max_length=1000)
