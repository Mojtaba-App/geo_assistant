"""Help copy structure and safe HTML for the Help tab.

No Qt imports here so unit tests can check the guide without QGIS.
"""

from __future__ import annotations

import html

from .i18n import is_rtl, text

SECTIONS: tuple[tuple[str, str], ...] = (
    ("help.start.title", "help.start.body"),
    ("help.connect.title", "help.connect.body"),
    ("help.test.title", "help.test.body"),
    ("help.ask.title", "help.ask.body"),
    ("help.generate.title", "help.generate.body"),
    ("help.output.title", "help.output.body"),
    ("help.code.title", "help.code.body"),
    ("help.expression.title", "help.expression.body"),
    ("help.processing.title", "help.processing.body"),
    ("help.safety.title", "help.safety.body"),
)


def help_html(*, font_css: str = "") -> str:
    """Build escaped HTML so catalog text cannot inject markup."""
    align = "right" if is_rtl() else "left"
    direction = "rtl" if is_rtl() else "ltr"
    style = f' style="{font_css}"' if font_css else ""
    chunks = [f'<div dir="{direction}" align="{align}"{style}>']
    for title_key, body_key in SECTIONS:
        title = html.escape(text(title_key))
        chunks.append(
            '<p style="margin:14px 0 6px 0; font-weight:700; font-size:13px;">'
            f"{title}</p>"
        )
        chunks.append(body_html(text(body_key)))
    chunks.append("</div>")
    return "".join(chunks)


def body_html(raw: str) -> str:
    """Turn plain lines and bullet lines into safe HTML paragraphs/lists."""
    lines = [line.rstrip() for line in raw.splitlines()]
    parts: list[str] = []
    bullets: list[str] = []

    def flush_bullets() -> None:
        nonlocal bullets
        if not bullets:
            return
        items = "".join(f"<li>{html.escape(item)}</li>" for item in bullets)
        parts.append(
            '<ul style="margin:4px 0 8px 0; padding-inline-start:1.2em;">'
            f"{items}</ul>"
        )
        bullets = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            flush_bullets()
            continue
        if stripped.startswith(("•", "-", "–")):
            bullets.append(stripped.lstrip("•-– ").strip())
            continue
        flush_bullets()
        parts.append(
            f'<p style="margin:4px 0 8px 0; line-height:1.45;">'
            f"{html.escape(stripped)}</p>"
        )
    flush_bullets()
    return "".join(parts)
