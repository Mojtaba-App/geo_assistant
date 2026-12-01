"""Validate OpenAI-compatible base URLs.

HTTPS is required except for a loopback host. SSL verification is never
disabled here.
"""

from urllib.parse import urlparse

from .i18n import text

_LOOPBACK_NAMES = {"localhost", "127.0.0.1", "::1"}


def normalize_base_url(url: str) -> str:
    """Strip whitespace and one trailing slash."""
    return url.strip().rstrip("/")


def validate_base_url(url: str) -> str | None:
    """Return an error message, or None when the URL may be requested."""
    raw = normalize_base_url(url)
    if not raw:
        return text("url.empty")
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return text("url.scheme")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        return text("url.secret")
    host = parsed.hostname
    if not host:
        return text("url.host")
    if parsed.scheme == "http" and not is_loopback(host):
        return text("url.https")
    return None


def models_endpoint(url: str) -> str:
    """Return the ``/models`` URL for an OpenAI-compatible base URL."""
    base = normalize_base_url(url)
    if base.endswith("/models"):
        return base
    return base + "/models"


def is_loopback(hostname: str) -> bool:
    """Return True for localhost, ``*.localhost``, and 127.0.0.0/8."""
    host = hostname.strip().lower().rstrip(".")
    if host.startswith("[") and host.endswith("]"):
        host = host[1:-1]
    if host in _LOOPBACK_NAMES or host.endswith(".localhost"):
        return True
    parts = host.split(".")
    if len(parts) != 4:
        return False
    if not all(part.isdigit() and 0 <= int(part) <= 255 for part in parts):
        return False
    return parts[0] == "127"
