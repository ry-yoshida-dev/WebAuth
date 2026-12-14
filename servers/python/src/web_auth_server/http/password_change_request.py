"""Request body: the passwords before and after a change."""

from pydantic import BaseModel, Field


class PasswordChangeRequest(BaseModel):
    """The password so far and the new one."""

    current_password: str = Field(max_length=1000)
    new_password: str = Field(max_length=1000)
