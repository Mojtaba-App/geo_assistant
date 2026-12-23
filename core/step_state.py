"""Two-step workflow state for Generate then Run/Filter/Open. No Qt."""

from __future__ import annotations


def step_tones(generated: bool, completed: bool) -> tuple[str, str]:
    """Return visual tones for step 1 and step 2.

    ``current`` is the next action, ``done`` is green, ``off`` is dimmed.
    """
    if completed:
        return "done", "done"
    if generated:
        return "done", "off"
    return "current", "off"
