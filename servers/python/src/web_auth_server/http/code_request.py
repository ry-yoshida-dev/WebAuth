"""Request body: a code sent by email."""

from pydantic import BaseModel, Field


class CodeRequest(BaseModel):
    """A code sent by email."""

    code: str = Field(max_length=1000)
