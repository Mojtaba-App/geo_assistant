"""Detect simple tabular text for rich display and export."""

from __future__ import annotations

import csv
import io
import re

_SPLIT_SPACES = re.compile(r" {2,}")


def parse_table(text: str) -> list[list[str]] | None:
    """Return rows when the text looks like a table; otherwise None."""
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    if len(lines) < 2:
        return None
    for parser in (_from_tabs, _from_pipes, _from_csv, _from_spaces):
        rows = parser(lines)
        if rows is not None:
            return rows
    return None


def table_to_csv(rows: list[list[str]]) -> str:
    """Serialize rows as CSV text."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerows(rows)
    return buffer.getvalue()


def _from_tabs(lines: list[str]) -> list[list[str]] | None:
    if not all("\t" in line for line in lines[: min(5, len(lines))]):
        return None
    rows = [line.split("\t") for line in lines]
    return _normalize(rows)


def _from_pipes(lines: list[str]) -> list[list[str]] | None:
    useful = [line for line in lines if line.count("|") >= 1]
    if len(useful) < 2:
        return None
    rows: list[list[str]] = []
    for line in useful:
        stripped = line.strip().strip("|")
        if set(stripped.replace("|", "").strip()) <= {"-", "=", " "}:
            continue
        cells = [cell.strip() for cell in stripped.split("|")]
        rows.append(cells)
    return _normalize(rows)


def _from_csv(lines: list[str]) -> list[list[str]] | None:
    sample = "\n".join(lines[:8])
    if sample.count(",") < len(lines):
        return None
    try:
        rows = list(csv.reader(io.StringIO("\n".join(lines))))
    except csv.Error:
        return None
    return _normalize(rows)


def _from_spaces(lines: list[str]) -> list[list[str]] | None:
    split_lines = [_SPLIT_SPACES.split(line.strip()) for line in lines]
    if any(len(parts) < 2 for parts in split_lines[: min(4, len(split_lines))]):
        return None
    return _normalize(split_lines)


def _normalize(rows: list[list[str]]) -> list[list[str]] | None:
    cleaned = [[cell.strip() for cell in row] for row in rows if any(row)]
    if len(cleaned) < 2:
        return None
    width = max(len(row) for row in cleaned)
    if width < 2:
        return None
    # Require a stable column count for most rows.
    matching = sum(1 for row in cleaned if len(row) == width)
    if matching < max(2, int(len(cleaned) * 0.7)):
        return None
    return [row + [""] * (width - len(row)) for row in cleaned]
