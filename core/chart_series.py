"""Extract a safe numeric series from tabular run output (no Qt).

Charts are optional: return None when the payload is not a clear
label + number table. Limits keep rendering and exports bounded.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from .table_parse import parse_table

MAX_POINTS = 24
# Safety cap only; normal field names stay intact for bar/donut.
MAX_LABEL_CHARS = 160
_MIN_PIE_POINTS = 2
_DIGIT_MAP = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)
_NUMBER_CLEAN = re.compile(r"[^\d.\-eE+]")
# GIS-oriented unit codes; display abbreviations come from i18n.
_UNIT_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?i)(?:\bha\b|hectare|hectares|هکتار)"), "ha"),
    (re.compile(r"(?i)(?:km\s*²|km2|sq\.?\s*km|کیلومتر\s*مربع)"), "km2"),
    (re.compile(r"(?i)(?:m\s*²|m2|sq\.?\s*m|مترمربع|متر\s*مربع)"), "m2"),
    (re.compile(r"(?i)(?:\bkm\b|kilomet(?:re|er)s?|کیلومتر)(?!\s*مربع)"), "km"),
    (re.compile(r"(?i)(?:\bm\b|meters?|metres?|متر)(?!\s*مربع)"), "m"),
    (re.compile(r"(?i)(?:%|percent|percentage|درصد)"), "pct"),
    (
        re.compile(
            r"(?i)(?:\bcount\b|\bn\b|تعداد|عوارض|features?|population|جمعیت)"
        ),
        "count",
    ),
)
_CELL_UNIT_SUFFIX = re.compile(
    r"(?i)\s*(ha|km²|km2|m²|m2|km|m|%|هکتار|مترمربع|متر|کیلومتر|درصد)\s*$"
)


@dataclass(frozen=True)
class ChartPoint:
    label: str
    value: float


@dataclass(frozen=True)
class ChartSeries:
    """Normalized chart data ready for bar or pie rendering."""

    points: tuple[ChartPoint, ...]
    label_header: str = ""
    value_header: str = ""
    unit_code: str = ""
    truncated: bool = False

    def supports_bar(self) -> bool:
        return bool(self.points) and all(math.isfinite(p.value) for p in self.points)

    def supports_pie(self) -> bool:
        if len(self.points) < _MIN_PIE_POINTS:
            return False
        return all(math.isfinite(p.value) and p.value > 0 for p in self.points)

    def total(self) -> float:
        return float(sum(p.value for p in self.points))


def series_from_text(payload: str) -> ChartSeries | None:
    """Parse run-output text into a chart series when possible."""
    rows = parse_table(payload or "")
    if not rows:
        return None
    return series_from_table(rows)


def series_from_table(rows: list[list[str]]) -> ChartSeries | None:
    """Build a series from header + body rows, or None if unsuitable."""
    if not rows or len(rows) < 2:
        return None
    width = max(len(row) for row in rows)
    if width < 2:
        return None
    normalized = [row + [""] * (width - len(row)) for row in rows]
    header = normalized[0]
    body = normalized[1:]
    label_col, value_col = _pick_columns(header, body)
    if label_col is None or value_col is None:
        return None

    points: list[ChartPoint] = []
    cell_units: list[str] = []
    for row in body:
        number, cell_unit = parse_number_with_unit(row[value_col])
        if number is None or not math.isfinite(number):
            continue
        if cell_unit:
            cell_units.append(cell_unit)
        label = _full_label(row[label_col])
        if not label:
            label = f"#{len(points) + 1}"
        points.append(ChartPoint(label=label, value=float(number)))

    if not points:
        return None

    truncated = len(points) > MAX_POINTS
    if truncated:
        # Keep the largest magnitudes so the chart stays informative.
        points = sorted(points, key=lambda item: abs(item.value), reverse=True)[
            :MAX_POINTS
        ]

    label_header = _clean_label(header[label_col]) if label_col < len(header) else ""
    value_header = _clean_label(header[value_col]) if value_col < len(header) else ""
    unit_code = infer_unit_code(value_header, cell_units)
    return ChartSeries(
        points=tuple(points),
        label_header=label_header,
        value_header=value_header,
        unit_code=unit_code,
        truncated=truncated,
    )


def infer_unit_code(header: str, cell_units: list[str] | None = None) -> str:
    """Return a stable unit code from header text and optional cell suffixes."""
    from_header = _match_unit(header or "")
    if from_header:
        return from_header
    units = [code for code in (cell_units or []) if code]
    if not units:
        return ""
    # Require a clear majority so mixed columns stay unitless.
    winner = max(set(units), key=units.count)
    if units.count(winner) >= max(1, int(len(units) * 0.6)):
        return winner
    return ""


def parse_number(cell: str) -> float | None:
    """Parse a spreadsheet-like numeric cell; reject formulas and junk."""
    value, _unit = parse_number_with_unit(cell)
    return value


def parse_number_with_unit(cell: str) -> tuple[float | None, str]:
    """Parse value and optional trailing unit suffix (``12.5 ha`` → ha)."""
    raw = (cell or "").strip()
    if not raw or raw.startswith(("=", "@")):
        return None, ""
    if any(ch in raw for ch in "<>{}[]\"'`\\"):
        return None, ""
    unit = ""
    match = _CELL_UNIT_SUFFIX.search(raw)
    if match:
        unit = _normalize_unit_token(match.group(1))
        raw = raw[: match.start()].strip()
    normalized = raw.translate(_DIGIT_MAP).replace("\u066b", ".").replace("\u066c", ",")
    normalized = normalized.replace(",", "")
    # Keep face value for % (50% → 50) so charts show readable percentages.
    if normalized.endswith("%"):
        normalized = normalized[:-1].strip()
        if not unit:
            unit = "pct"
    normalized = _NUMBER_CLEAN.sub("", normalized)
    if normalized in {"", "-", ".", "+", "-.", "+."}:
        return None, ""
    try:
        value = float(normalized)
    except ValueError:
        return None, ""
    if not math.isfinite(value):
        return None, ""
    return value, unit


def _match_unit(text: str) -> str:
    blob = (text or "").strip()
    if not blob:
        return ""
    for pattern, code in _UNIT_RULES:
        if pattern.search(blob):
            return code
    return ""


def _normalize_unit_token(token: str) -> str:
    key = (token or "").strip().lower().replace("²", "2")
    mapping = {
        "ha": "ha",
        "هکتار": "ha",
        "km2": "km2",
        "کیلومتر": "km",
        "m2": "m2",
        "مترمربع": "m2",
        "km": "km",
        "m": "m",
        "متر": "m",
        "%": "pct",
        "درصد": "pct",
    }
    return mapping.get(key, _match_unit(token))


def pie_slices(values: list[float]) -> list[tuple[float, float]]:
    """Return (start_angle_deg, span_deg) pairs, counter-clockwise from 90°."""
    total = sum(values)
    if total <= 0:
        return []
    start = 90.0
    slices: list[tuple[float, float]] = []
    for value in values:
        span = 360.0 * (value / total)
        slices.append((start, span))
        start += span
    return slices


def _pick_columns(
    header: list[str], body: list[list[str]]
) -> tuple[int | None, int | None]:
    width = len(header)
    numeric_scores = []
    for col in range(width):
        score = sum(1 for row in body if parse_number(row[col]) is not None)
        numeric_scores.append(score)
    if not any(score > 0 for score in numeric_scores):
        return None, None

    # Prefer the rightmost strongest numeric column as values.
    best_score = max(numeric_scores)
    value_col = max(
        (col for col, score in enumerate(numeric_scores) if score == best_score),
        default=None,
    )
    if value_col is None or best_score < max(1, int(len(body) * 0.5)):
        return None, None

    label_scores: list[tuple[int, int]] = []
    for col in range(width):
        if col == value_col:
            continue
        non_numeric = sum(1 for row in body if parse_number(row[col]) is None)
        nonempty = sum(1 for row in body if (row[col] or "").strip())
        label_scores.append((non_numeric + nonempty, col))
    if not label_scores:
        return None, None
    label_scores.sort(reverse=True)
    label_col = label_scores[0][1]
    return label_col, value_col


def _clean_label(value: str) -> str:
    """Collapse whitespace for column headers (chart titles stay short)."""
    text = " ".join((value or "").split())
    if len(text) > 48:
        return text[:47] + "…"
    return text


def _full_label(value: str) -> str:
    """Keep category/field names complete for bar and donut charts."""
    text = " ".join((value or "").split())
    if len(text) > MAX_LABEL_CHARS:
        return text[: MAX_LABEL_CHARS - 1] + "…"
    return text
