"""Timeout wording shared by the network clients and the pure parsers."""

from .i18n import digits, text

CONNECTION_TIMEOUT_S = 20
GENERATION_TIMEOUT_S = 90


def connection_timeout_message() -> str:
    """Explain a connection test that received nothing before its limit."""
    return text("timeout.connection", seconds=digits(CONNECTION_TIMEOUT_S))


def generation_timeout_message() -> str:
    """Explain a generation request that did not finish before its limit."""
    return text("timeout.generation", seconds=digits(GENERATION_TIMEOUT_S))


def persian_digits(value: int) -> str:
    """Digits for the active interface language."""
    return digits(value)
