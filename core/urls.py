"""Validate OpenAI-compatible base URLs.

HTTPS is required except for a loopback host. SSL verification is never
disabled here.
"""

from urllib.parse import urlparse

_LOOPBACK_NAMES = {"localhost", "127.0.0.1", "::1"}


def normalize_base_url(url: str) -> str:
    """Strip whitespace and one trailing slash."""
    return url.strip().rstrip("/")


def validate_base_url(url: str) -> str | None:
    """Return a Persian error message, or None when the URL may be requested."""
    raw = normalize_base_url(url)
    if not raw:
        return "نشانی پایه را وارد کنید."
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return "نشانی باید با http:// یا https:// شروع شود."
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        return "کلید را داخل نشانی ننویسید؛ آن را فقط در فیلد کلید وارد کنید."
    host = parsed.hostname
    if not host:
        return "نام میزبان در نشانی پیدا نشد."
    if parsed.scheme == "http" and not is_loopback(host):
        return "برای سرورهای غیر از localhost فقط https مجاز است."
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
