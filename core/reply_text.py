"""Parse a chat completion and split code from a Persian explanation.

This module does not import QGIS or Qt.
"""

import json
import re

from ..utils.text import first_strong_direction
from .notices import generation_timeout_message

_FENCE = re.compile(r"```([A-Za-z0-9_+-]*)[^\n]*\n?(.*?)```", re.DOTALL)
_SECRET_MIN_LENGTH = 8


def interpret_chat_http(
    status: int | None,
    body: str,
    transport: str | None,
    api_key: str,
) -> tuple[bool, str, str]:
    """Return success, a Persian message, and the assistant text."""
    safe_body = _redact(body, api_key).lstrip("\ufeff")
    if transport == "canceled":
        return False, "تولید لغو شد.", ""
    if status is None or status < 100:
        return False, _transport_message(transport), ""
    if status in {401, 403}:
        return False, "دسترسی رد شد. کلید API همین تب را بررسی کنید.", ""
    if status == 404:
        return False, "مسیر گفتگو پیدا نشد. نشانی پایه را معمولاً تا /v1 وارد کنید.", ""
    if status == 429:
        return False, "تعداد درخواست زیاد بود. کمی بعد دوباره تولید کنید.", ""
    if status >= 500:
        return False, f"سرور خطا داد (کد {status}). کمی بعد دوباره تولید کنید.", ""
    if status < 200 or status >= 300:
        detail = _error_detail(safe_body)
        extra = f" {detail}" if detail else ""
        return False, f"سرور درخواست را رد کرد (کد {status}).{extra}", ""
    content = _content_from_body(safe_body)
    if not content:
        return False, "سرور متنی برنگرداند. نام مدل و نشانی را بررسی کنید.", ""
    return True, "پاسخ دریافت شد.", content


def split_fenced(text: str) -> tuple[str, str]:
    """Return the first fenced block and the text outside it."""
    match = _FENCE.search(text)
    if match is None:
        return text.strip(), ""
    body = match.group(2).strip()
    explanation = (text[: match.start()] + text[match.end() :]).strip()
    return body, explanation


def expression_from_reply(text: str) -> tuple[str, str]:
    """Return one QGIS expression and any Persian explanation."""
    if "```" in text:
        return split_fenced(text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return "", ""
    for index, line in enumerate(lines):
        if first_strong_direction(line) != "rtl":
            others = lines[:index] + lines[index + 1 :]
            return line, "\n".join(others)
    return lines[0], "\n".join(lines[1:])


def _content_from_body(body: str) -> str:
    stripped = body.lstrip()
    if not stripped or stripped.lower().startswith(("<!doctype", "<html")):
        return ""
    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError:
        return ""
    return _chat_content(payload).strip()


def _chat_content(payload: object) -> str:
    if not isinstance(payload, dict):
        return ""
    output_text = payload.get("output_text")
    if isinstance(output_text, str):
        return output_text
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        return ""
    first = choices[0]
    if not isinstance(first, dict):
        return ""
    message = first.get("message")
    if isinstance(message, dict):
        content = message.get("content")
        if isinstance(content, str):
            return content
    text = first.get("text")
    if isinstance(text, str):
        return text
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
    if isinstance(error, dict) and isinstance(error.get("message"), str):
        message = error["message"]
    elif isinstance(error, str):
        message = error
    message = " ".join(message.split())
    if len(message) > 160:
        return message[:157] + "…"
    return message


def _transport_message(transport: str | None) -> str:
    messages = {
        "timeout": generation_timeout_message(),
        "refused": "سرور اتصال را نپذیرفت. سرویس و نشانی را بررسی کنید.",
        "dns": "میزبان پیدا نشد. نشانی پایه را بررسی کنید.",
        "ssl": "گواهی SSL تأیید نشد. بررسی گواهی در QGIS خاموش نمی‌شود.",
        "auth": "دسترسی رد شد. کلید API همین تب را بررسی کنید.",
        "proxy": "اتصال از طریق پروکسی QGIS برقرار نشد.",
    }
    if transport is None:
        return "پاسخی از سرور نرسید. نشانی و اتصال شبکه را بررسی کنید."
    return messages.get(transport, "تولید انجام نشد. نشانی، مدل و کلید را بررسی کنید.")


def _redact(text: str, secret: str) -> str:
    if len(secret) >= _SECRET_MIN_LENGTH and secret in text:
        return text.replace(secret, "••••")
    return text
