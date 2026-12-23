"""Build a bounded model request that revises the current tab output.

No Qt or QGIS imports, so unit tests can check clipping and wording.
"""

from __future__ import annotations

MAX_ORIGINAL = 2000
MAX_OUTPUT = 8000
MAX_INSTRUCTION = 800
MAX_FAILURE = 1500


def clip_text(value: str, limit: int) -> str:
    """Return stripped text, shortened with an ellipsis when needed."""
    text = (value or "").strip()
    if limit < 2 or len(text) <= limit:
        return text
    return text[: limit - 1] + "…"


def refine_block_key(original: str, output: str, instruction: str) -> str:
    """Return a catalog key when Refine cannot start, otherwise empty."""
    if not (output or "").strip():
        return "status.need_output"
    if not (original or "").strip():
        return "status.need_refine_prompt"
    if not (instruction or "").strip():
        return "status.need_refine"
    return ""


def original_request(sent_prompt: str, prompt_box: str) -> str:
    """Prefer the last sent request so an edited box does not erase context."""
    sent = (sent_prompt or "").strip()
    if sent:
        return sent
    return (prompt_box or "").strip()


def refine_user_text(
    *,
    original: str,
    output: str,
    instruction: str,
    failure: str = "",
    context: str = "",
    catalog: str = "",
) -> str:
    """Compose one user message: original request, current result, revision."""
    original = clip_text(original, MAX_ORIGINAL)
    output = clip_text(output, MAX_OUTPUT)
    instruction = clip_text(instruction, MAX_INSTRUCTION)
    failure = clip_text(" ".join((failure or "").split()), MAX_FAILURE)
    parts = [
        "Revise the previous result. Keep the same output format.",
        "Do not run code, apply a filter, or open a Processing tool.",
        "",
        "Original request:",
        original,
        "",
        "Current result:",
        output,
        "",
        "Revision request:",
        instruction,
    ]
    if failure:
        parts.extend(
            ["", "Previous failure. Fix it if it still applies:", failure]
        )
    extra = (context or "").strip()
    if extra:
        parts.extend(["", extra])
    catalog_text = (catalog or "").strip()
    if catalog_text:
        parts.extend(
            [
                "",
                "Installed algorithms that match the request (id | name):",
                catalog_text,
            ]
        )
    return "\n".join(parts)
