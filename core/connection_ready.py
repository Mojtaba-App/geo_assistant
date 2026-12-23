"""Check that a connection form is complete before save or apply-all."""

from __future__ import annotations

from urllib.parse import urlparse

from .urls import is_loopback, normalize_base_url, validate_base_url


def connection_setup_error(url: str, model: str, api_key: str) -> str:
    """Return a catalog key when URL, model, or key is still missing.

    Localhost may omit the API key. Cloud and LAN URLs need a key.
    """
    raw = normalize_base_url(url)
    model_name = (model or "").strip()
    key = (api_key or "").strip()
    missing_url = not raw
    missing_model = not model_name
    missing_key = _key_required(raw) and not key
    if missing_url and missing_model and missing_key:
        return "connection.need_all"
    if missing_url and missing_model:
        return "connection.need_url_model"
    if missing_url and missing_key:
        return "connection.need_url_key"
    if missing_model and missing_key:
        return "connection.need_model_key"
    if missing_url:
        return "url.empty"
    if missing_model:
        return "chat.no_model"
    if missing_key:
        return "connection.need_key"
    invalid = validate_base_url(raw)
    if invalid:
        # validate_base_url returns a translated sentence, not a key.
        return invalid
    return ""


def _key_required(url: str) -> bool:
    if not url:
        return True
    host = urlparse(url).hostname or ""
    return not is_loopback(host)
