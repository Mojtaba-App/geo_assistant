"""Remember recent successful tab actions. No secrets are stored."""

from __future__ import annotations

import json
from dataclasses import dataclass

_KEYS = {
    "code": "geo_assistant/history/code",
    "expression": "geo_assistant/history/expression",
    "processing": "geo_assistant/history/processing",
}
_MAX_ITEMS = 12
_MAX_PROMPT = 2000
_MAX_OUTPUT = 8000
_PREVIEW = 42


@dataclass(frozen=True)
class ActionRecord:
    prompt: str
    output: str
    kind: str


def load_history(profile_id: str) -> list[ActionRecord]:
    """Return newest-first history for one work tab."""
    key = _KEYS.get(profile_id)
    settings = _settings()
    if key is None or settings is None:
        return []
    return parse_history(settings.value(key, ""))


def remember_action(
    profile_id: str, prompt: str, output: str, kind: str = "generate"
) -> list[ActionRecord]:
    """Prepend one action, drop duplicates, and persist a short list."""
    if profile_id not in _KEYS:
        return []
    records = push_record(load_history(profile_id), prompt, output, kind)
    settings = _settings()
    if settings is not None:
        settings.setValue(_KEYS[profile_id], dump_history(records))
    return records


def parse_history(raw: object) -> list[ActionRecord]:
    """Parse stored JSON into records. Invalid payloads become an empty list."""
    if not raw:
        return []
    try:
        payload = json.loads(str(raw))
    except (TypeError, ValueError, json.JSONDecodeError):
        return []
    if not isinstance(payload, list):
        return []
    records: list[ActionRecord] = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        prompt = str(item.get("prompt") or "")[:_MAX_PROMPT]
        output = str(item.get("output") or "")[:_MAX_OUTPUT]
        kind = str(item.get("kind") or "generate")
        if not prompt and not output:
            continue
        records.append(ActionRecord(prompt=prompt, output=output, kind=kind))
        if len(records) >= _MAX_ITEMS:
            break
    return records


def dump_history(records: list[ActionRecord]) -> str:
    """Serialize records for QgsSettings."""
    return json.dumps(
        [
            {"prompt": item.prompt, "output": item.output, "kind": item.kind}
            for item in records[:_MAX_ITEMS]
        ],
        ensure_ascii=False,
    )


def push_record(
    existing: list[ActionRecord], prompt: str, output: str, kind: str = "generate"
) -> list[ActionRecord]:
    """Return a newest-first list with ``prompt``/``output`` moved to the front."""
    prompt = (prompt or "").strip()[:_MAX_PROMPT]
    output = (output or "").strip()[:_MAX_OUTPUT]
    if not prompt and not output:
        return list(existing[:_MAX_ITEMS])
    fresh = ActionRecord(prompt=prompt, output=output, kind=kind or "generate")
    kept = [
        item
        for item in existing
        if not (item.prompt == fresh.prompt and item.output == fresh.output)
    ]
    return [fresh, *kept][:_MAX_ITEMS]


def preview_label(record: ActionRecord) -> str:
    """Short one-line label for the history menu."""
    source = record.prompt or record.output
    line = " ".join(source.split())
    if len(line) > _PREVIEW:
        return line[: _PREVIEW - 1] + "…"
    return line or "…"


def _settings():
    try:
        from qgis.core import QgsApplication, QgsSettings
    except ImportError:
        return None
    if QgsApplication.instance() is None:
        return None
    return QgsSettings()
