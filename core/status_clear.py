"""Which dock status lines should fade back to Ready."""

from __future__ import annotations

# Long enough to read a success line; short enough not to linger.
STATUS_CLEAR_MS = 4000

_EPHEMERAL_PLAIN_KEYS = frozenset(
    {
        "status.copied",
        "status.cleared",
        "status.sample_full",
        "status.generate_canceled",
        "status.open_canceled",
        "status.run_canceled",
        "connection.canceled",
        "connection.saved",
    }
)


def should_auto_clear(tone: str, key: str | None = None) -> bool:
    """True for success/ok lines and a few short plain notices."""
    if tone == "ok":
        return True
    return tone == "plain" and key in _EPHEMERAL_PLAIN_KEYS
