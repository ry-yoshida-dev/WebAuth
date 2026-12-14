"""Languages the emails are written in."""

from enum import Enum
from typing import Self


class Locale(Enum):
    """Language of the text sent to a user."""

    JAPANESE = "ja"
    ENGLISH = "en"

    @classmethod
    def from_accept_language(cls, header: str | None) -> Self:
        """Choose the first supported language of an ``Accept-Language`` header.

        Quality values are ignored, since browsers list the languages by preference.

        Parameters
        ----------
        header : str | None
            Value of the header, or None when the request has none.

        Returns
        -------
        Self
            The language chosen, English when none is supported.
        """
        supported: dict[str, Self] = {locale.value: locale for locale in cls}
        for entry in (header or "").split(","):
            language: str = entry.split(";")[0].strip().split("-")[0].lower()
            if language in supported:
                return supported[language]
        return supported["en"]
