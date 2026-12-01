"""Hard limits for model replies and request size.

These caps reduce runaway cost and oversized payloads. They are not a sandbox.
"""

MAX_COMPLETION_TOKENS = 4096
MAX_RESPONSE_CHARS = 120_000
MAX_NETWORK_BODY_CHARS = 1_000_000


def clip_assistant_text(content: str) -> tuple[str, bool]:
    """Return text clipped to ``MAX_RESPONSE_CHARS`` and whether it was cut."""
    if len(content) <= MAX_RESPONSE_CHARS:
        return content, False
    return content[:MAX_RESPONSE_CHARS], True


def chat_payload(model: str, system_text: str, user_text: str) -> dict[str, object]:
    """Build one OpenAI-compatible chat body with a token cap."""
    return {
        "model": model.strip(),
        "temperature": 0.2,
        "max_tokens": MAX_COMPLETION_TOKENS,
        "messages": [
            {"role": "system", "content": system_text},
            {"role": "user", "content": user_text},
        ],
    }
