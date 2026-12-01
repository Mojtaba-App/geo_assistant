"""Turn an HTTP ``/models`` response into a Persian result.

This module does not import QGIS or Qt, so it can be tested on its own.
The API key is used only to redact it from a server message.
"""

import json

from .notices import connection_timeout_message

_SECRET_MIN_LENGTH = 8


def interpret_models_http(
    status: int | None,
    body: str,
    transport: str | None,
    api_key: str,
) -> tuple[bool, str, list[str]]:
    """Return success, a Persian message, and model ids.

    ``transport`` is a short token from the network layer, or None when the
    socket itself reported no error. HTTP status wins when the server replied.
    """
    safe_body = _redact(body, api_key).lstrip("\ufeff")
    if transport == "canceled":
        return False, "آزمایش اتصال لغو شد.", []
    if status is not None and status >= 100:
        return _from_status(status, safe_body)
    if transport:
        return False, _transport_message(transport), []
    return False, "پاسخی از سرور نرسید. نشانی و اتصال شبکه را بررسی کنید.", []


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
        return (
            False,
            (
                "دسترسی رد شد. کلید API را بررسی کنید. "
                "برای سرور محلی کلید می‌تواند خالی باشد."
            ),
            [],
        )
    if status == 404:
        return (
            False,
            ("مسیر models پیدا نشد. نشانی پایه را معمولاً تا /v1 وارد کنید."),
            [],
        )
    if status == 429:
        return False, "تعداد درخواست زیاد بود. کمی بعد دوباره تست کنید.", []
    if status >= 500:
        return False, f"سرور خطا داد (کد {status}). کمی بعد دوباره تست کنید.", []
    if status < 200 or status >= 300:
        detail = _error_detail(body)
        extra = f" {detail}" if detail else ""
        return False, f"سرور درخواست را رد کرد (کد {status}).{extra}", []
    return _parse_success(body)


def _parse_success(body: str) -> tuple[bool, str, list[str]]:
    stripped = body.lstrip()
    lowered = stripped.lower()
    if lowered.startswith(("<!doctype", "<html")):
        return False, "پاسخ، فهرست مدل نبود. نشانی پایه را تا /v1 بررسی کنید.", []
    if not stripped:
        return (
            True,
            "اتصال برقرار شد، اما پاسخ خالی بود. نام مدل را خودتان بنویسید.",
            [],
        )
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        return False, "سرور پاسخ JSON معتبر نداد. نشانی پایه را بررسی کنید.", []
    model_ids = parse_model_ids(payload)
    if model_ids:
        return True, f"اتصال برقرار شد. {len(model_ids)} مدل دریافت شد.", model_ids
    return (
        True,
        "اتصال برقرار شد، اما فهرستی از مدل‌ها در پاسخ نبود. نام مدل را خودتان بنویسید.",
        [],
    )


def _transport_message(transport: str) -> str:
    messages = {
        "timeout": connection_timeout_message(),
        "refused": "سرور اتصال را نپذیرفت. سرویس را روشن کنید و نشانی را بررسی کنید.",
        "dns": "میزبان پیدا نشد. نشانی پایه را بررسی کنید.",
        "ssl": "گواهی SSL تأیید نشد. بررسی گواهی در QGIS خاموش نمی‌شود.",
        "auth": "دسترسی رد شد. کلید API را بررسی کنید. برای سرور محلی کلید می‌تواند خالی باشد.",
        "not_found": "مسیر models پیدا نشد. نشانی پایه را معمولاً تا /v1 وارد کنید.",
        "redirect": "تغییر مسیر نشانی نامعتبر بود. نشانی پایه را بررسی کنید.",
        "proxy": "اتصال از طریق پروکسی QGIS برقرار نشد. تنظیم پروکسی را بررسی کنید.",
        "server": "سرور خطا داد. کمی بعد دوباره تست کنید.",
    }
    return messages.get(
        transport,
        "اتصال برقرار نشد. نشانی، پروکسی QGIS و روشن بودن سرور را بررسی کنید.",
    )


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


def _redact(text: str, secret: str) -> str:
    if len(secret) >= _SECRET_MIN_LENGTH and secret in text:
        return text.replace(secret, "••••")
    return text
