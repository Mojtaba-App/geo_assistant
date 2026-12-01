"""Attach the previous failure to one repeat of the same request."""

_LIMIT = 1500


def followup_note(prompt: str, previous_prompt: str, failure: str) -> str:
    """Return extra model text only when the user repeats the failed request."""
    if not failure.strip() or prompt != previous_prompt:
        return ""
    clipped = " ".join(failure.split())
    if len(clipped) > _LIMIT:
        clipped = clipped[: _LIMIT - 1] + "…"
    return (
        "\n\nThe previous attempt failed. Fix that failure. "
        "Do not repeat the same approach.\n" + clipped
    )
