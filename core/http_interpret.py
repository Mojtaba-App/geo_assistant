"""Turn an HTTP ``/models`` response into a result in the active language.

This module does not import QGIS or Qt, so it can be tested on its own.
The API key is used only to redact it from a server message.
"""

import json

from .i18n import digits, text
from .notices import connection_timeout_message

_SECRET_MIN_LENGTH = 8


def interpret_models_http(
    status: int | None,
    body: str,
    transport: str | None,
    api_key: str,
) -> tuple[bool, str, list[str]]:
    """Return success, a message, and model ids.

    ``transport`` is a short token from the network layer, or None when the
    socket itself reported no error. HTTP status wins when the server replied.
    """
    safe_body = _redact(body, api_key).lstrip("\ufeff")
    if transport == "canceled":
        return False, text("http.canceled"), []
    if status is not None and status >= 100:
        return _from_status(status, safe_body)
    if transport:
        return False, _transport_message(transport), []
    return False, text("http.none"), []


def parse_model_ids(payload: object) -> list[str]:
    """Collect model ids from OpenAI-style or alternate list payloads."""
    if not isinstance(payload, dict):
        return []
    found: list[str] = []
    _collect(payload.get("data"), found)
    _collect(payload.get("models"), found)
    unique: list[str] = []
    seen: set[str] = set()
    for model_id in found:
        if model_id not in seen:
            seen.add(model_id)
            unique.append(model_id)
    return unique


def _from_status(status: int, body: str) -> tuple[bool, str, list[str]]:
    if status in {401, 403}:
        return False, text("http.auth"), []
    if status == 404:
        return False, text("http.not_found"), []
    if status == 429:
        return False, text("http.rate"), []
    code = digits(status)
    if status >= 500:
        return False, text("http.server", status=code), []
    if status < 200 or status >= 300:
        detail = _error_detail(body)
        extra = f" {detail}" if detail else ""
        return False, text("http.rejected", status=code, extra=extra), []
    return _parse_success(body)


def _parse_success(body: str) -> tuple[bool, str, list[str]]:
    stripped = body.lstrip()
    lowered = stripped.lower()
    if lowered.startswith(("<!doctype", "<html")):
        return False, text("http.html"), []
    if not stripped:
        return True, text("http.empty"), []
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        return False, text("http.json"), []
    model_ids = parse_model_ids(payload)
    if model_ids:
        return True, text("http.connected", count=digits(len(model_ids))), model_ids
    return True, text("http.no_list"), []


def _transport_message(transport: str) -> str:
    messages = {
        "timeout": connection_timeout_message(),
        "refused": text("http.refused"),
        "dns": text("http.dns"),
        "ssl": text("http.ssl"),
        "auth": text("http.auth"),
        "not_found": text("http.not_found"),
        "redirect": text("http.redirect"),
        "proxy": text("http.proxy"),
        "server": text("http.server_short"),
    }
    return messages.get(transport, text("http.generic"))


def _collect(value: object, found: list[str]) -> None:
    if not isinstance(value, list):
        return
    for item in value:
        model_id = _model_id(item)
        if model_id:
            found.append(model_id)


def _model_id(item: object) -> str:
    if isinstance(item, str):
        return item.strip()
    if isinstance(item, dict):
        for key in ("id", "name", "model"):
            value = item.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
    return ""


def _error_detail(body: str) -> str:
    try:
        payload = json.loads(body) if body.strip() else {}
    except json.JSONDecodeError:
        return ""
    if not isinstance(payload, dict):
        return ""
    error = payload.get("error")
    message = ""
    if isinstance(error, dict):
        raw = error.get("message", "")
        if isinstance(raw, str):
            message = raw
    elif isinstance(error, str):
        message = error
    message = " ".join(message.split())
    if len(message) > 160:
        message = message[:157] + "…"
    return message


def redact_secret(value: str, secret: str) -> str:
    """Hide a key before a response body is kept for a language switch."""
    return _redact(value, secret)


def _redact(text: str, secret: str) -> str:
    if len(secret) >= _SECRET_MIN_LENGTH and secret in text:
        return text.replace(secret, "••••")
    return text
