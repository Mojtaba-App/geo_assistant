"""Read a suggested Processing sequence from a model reply.

This module does not import QGIS. It does not decide whether an id is installed.
"""

import re

from .reply_text import split_fenced

_ALGORITHM_ID = re.compile(r"\b([A-Za-z][\w.-]*:[\w.-]+)\b")
_LEADING = re.compile(r"^[\d\.\)\-\s:—–]+")


def processing_steps(text: str) -> tuple[list[tuple[str, str]], str]:
    """Return ordered ``(algorithm id, Persian reason)`` pairs and the overview."""
    if "```" in text:
        body, overview = split_fenced(text)
    else:
        body, overview = text, ""
    steps: list[tuple[str, str]] = []
    seen: set[str] = set()
    for line in body.splitlines():
        found = _ALGORITHM_ID.findall(line)
        if not found:
            continue
        algorithm_id = found[0]
        if algorithm_id in seen:
            continue
        seen.add(algorithm_id)
        reason = line
        for token in found:
            reason = reason.replace(token, "")
        reason = _LEADING.sub("", reason).strip(" -—:.")
        steps.append((algorithm_id, reason))
    return steps, overview.strip()


def render_plan(
    steps: list[tuple[str, str]], names: dict[str, str] | None = None
) -> str:
    """Format accepted steps. ``names`` maps an id to its toolbox title."""
    labels = names or {}
    lines: list[str] = []
    for index, (algorithm_id, reason) in enumerate(steps, start=1):
        title = labels.get(algorithm_id, "").strip()
        head = f"{title} ({algorithm_id})" if title else algorithm_id
        if reason:
            lines.append(f"{index}. {head} — {reason}")
        else:
            lines.append(f"{index}. {head}")
    return "\n".join(lines)
