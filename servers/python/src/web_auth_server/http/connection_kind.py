"""Types of ASGI connections."""

from enum import StrEnum


class ConnectionKind(StrEnum):
    """Type of an ASGI connection scope."""

    HTTP = "http"
    WEBSOCKET = "websocket"
    LIFESPAN = "lifespan"
