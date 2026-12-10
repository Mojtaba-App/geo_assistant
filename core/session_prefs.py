"""Remember light UI prefs: last tab and prompt drafts. No secrets."""

from __future__ import annotations

from qgis.core import QgsSettings

from .profiles import PROFILE_CODE, PROFILE_EXPRESSION, PROFILE_PROCESSING

_TAB_KEY = "geo_assistant/ui_last_tab"
_DRAFT_KEYS = {
    PROFILE_CODE: "geo_assistant/draft/code",
    PROFILE_EXPRESSION: "geo_assistant/draft/expression",
    PROFILE_PROCESSING: "geo_assistant/draft/processing",
}
_TAB_IDS = (PROFILE_CODE, PROFILE_EXPRESSION, PROFILE_PROCESSING, "help")
_MAX_DRAFT_CHARS = 8000


def load_last_tab() -> str:
    """Return a known tab id, defaulting to code."""
    value = str(QgsSettings().value(_TAB_KEY, PROFILE_CODE) or PROFILE_CODE).strip()
    return value if value in _TAB_IDS else PROFILE_CODE


def save_last_tab(tab_id: str) -> None:
    """Store the last work/help tab the user had open."""
    if tab_id in _TAB_IDS:
        QgsSettings().setValue(_TAB_KEY, tab_id)


def load_draft(profile_id: str) -> str:
    """Return the saved prompt draft for one work tab."""
    key = _DRAFT_KEYS.get(profile_id)
    if key is None:
        return ""
    value = QgsSettings().value(key, "")
    if value is None:
        return ""
    return str(value)[:_MAX_DRAFT_CHARS]


def save_draft(profile_id: str, text: str) -> None:
    """Persist a prompt draft. Empty text clears the stored draft."""
    key = _DRAFT_KEYS.get(profile_id)
    if key is None:
        return
    settings = QgsSettings()
    trimmed = text.strip()
    if not trimmed:
        settings.remove(key)
        return
    settings.setValue(key, trimmed[:_MAX_DRAFT_CHARS])
