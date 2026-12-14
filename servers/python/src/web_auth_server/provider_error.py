"""Error raised when a provider does not answer as expected."""


class ProviderError(Exception):
    """The provider refused a request, could not be reached, or answered unexpectedly."""
