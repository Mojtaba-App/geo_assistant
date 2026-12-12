"""Apply Persian right-to-left and English left-to-right direction."""

import html

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPalette
from qgis.PyQt.QtWidgets import QLabel, QWidget

from ..core.i18n import is_rtl
from ..utils.text import (
    contains_rtl_letter,
    first_strong_direction,
    iter_bidi_chunks,
    message_base_direction,
)
from .typeface import font_css

_RED_DARK = "#ffb4ab"
_RED_LIGHT = "#8f1d1d"
_GUIDE_DARK = "#d7e6ff"
_GUIDE_LIGHT = "#0a3d73"
_GUIDE_GROUND_DARK = "#1b2838"
_GUIDE_GROUND_LIGHT = "#e7f0fb"
_OK_DARK = "#b9f6ca"
_OK_LIGHT = "#0a5c34"
_OK_GROUND_DARK = "#143024"
_OK_GROUND_LIGHT = "#e7f6ee"
# Progress / hints: readable on light themes (not low-contrast gray-on-white).
_INFO_DARK = "#d5e3f5"
_INFO_LIGHT = "#123a63"
_INFO_GROUND_DARK = "#182230"
_INFO_GROUND_LIGHT = "#e8f0fa"
_PLAIN_DARK = "#e8eef5"
_PLAIN_LIGHT = "#1a2b3c"
_PLAIN_GROUND_DARK = "#151b22"
_PLAIN_GROUND_LIGHT = "#f2f5f9"


def ui_layout_direction() -> Qt.LayoutDirection:
    """Layout direction of the interface language."""
    if is_rtl():
        return Qt.LayoutDirection.RightToLeft
    return Qt.LayoutDirection.LeftToRight


def force_ltr(widget: QWidget) -> None:
    """Keep a URL, key, or other technical field left to right."""
    widget.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
    _set_alignment(widget, Qt.AlignmentFlag.AlignLeft, top=False)


def apply_widget_direction(
    widget: QWidget,
    text: str,
    default: str = "rtl",
    top: bool = False,
) -> None:
    """Align Latin text to the left and Persian text to the right."""
    direction = first_strong_direction(text) or default
    if direction == "ltr":
        qt_direction = Qt.LayoutDirection.LeftToRight
        horizontal = Qt.AlignmentFlag.AlignLeft
    else:
        qt_direction = Qt.LayoutDirection.RightToLeft
        horizontal = Qt.AlignmentFlag.AlignRight
    if widget.layoutDirection() != qt_direction:
        widget.setLayoutDirection(qt_direction)
    _set_alignment(widget, horizontal, top)
    _apply_document_direction(widget, qt_direction)


def align_persian(widget: QWidget, top: bool = False) -> None:
    """Pin interface copy to the side of the active language."""
    direction = ui_layout_direction()
    horizontal = (
        Qt.AlignmentFlag.AlignRight
        if direction == Qt.LayoutDirection.RightToLeft
        else Qt.AlignmentFlag.AlignLeft
    )
    widget.setLayoutDirection(direction)
    _set_alignment(widget, horizontal, top)
    _apply_document_direction(widget, direction)


def set_rtl_label(
    label: QLabel, text: str, top: bool = False, color: str | None = None
) -> None:
    """Show a message on the side of the active language."""
    label.setTextFormat(Qt.TextFormat.RichText)
    label.setText(_message_html(text, color, base_ltr=not is_rtl()))
    align_persian(label, top=top)


def set_message_label(
    label: QLabel, text: str, top: bool = False, color: str | None = None
) -> None:
    """Align by script. Mixed Persian keeps RTL, with Latin/number islands LTR."""
    base = message_base_direction(text, default="ltr" if not is_rtl() else "rtl")
    label.setTextFormat(Qt.TextFormat.RichText)
    label.setText(_message_html(text, color, base_ltr=base == "ltr"))
    if base == "ltr":
        label.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        _set_alignment(label, Qt.AlignmentFlag.AlignLeft, top)
        _apply_document_direction(label, Qt.LayoutDirection.LeftToRight)
        return
    label.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    _set_alignment(label, Qt.AlignmentFlag.AlignRight, top)
    _apply_document_direction(label, Qt.LayoutDirection.RightToLeft)


def rtl_tooltip(text: str) -> str:
    """Rich-text tooltip aligned for the active language."""
    return _rtl_html(text, None)


def message_color(widget: QWidget) -> str:
    """Red that stays readable on the dock background."""
    return _RED_DARK if _window_is_dark(widget) else _RED_LIGHT


def apply_status_color(label: QLabel, tone: str) -> str:
    """Color a status line. ``guide`` is blue, so model text is not red or pink."""
    dark = _window_is_dark(label)
    if tone == "guide":
        color = _GUIDE_DARK if dark else _GUIDE_LIGHT
        ground = _GUIDE_GROUND_DARK if dark else _GUIDE_GROUND_LIGHT
        _paint_panel(label, color, ground)
        return color
    if tone == "ok":
        color = _OK_DARK if dark else _OK_LIGHT
        ground = _OK_GROUND_DARK if dark else _OK_GROUND_LIGHT
        _paint_panel(label, color, ground)
        return color
    if tone in {"info", "progress"}:
        color = _INFO_DARK if dark else _INFO_LIGHT
        ground = _INFO_GROUND_DARK if dark else _INFO_GROUND_LIGHT
        _paint_panel(label, color, ground)
        return color
    if tone == "alert":
        color = _RED_DARK if dark else _RED_LIGHT
        label.setStyleSheet(
            f"color: {color}; background: transparent; font-weight: 600; {font_css()}"
        )
        return color
    # plain: soft panel so hints stay readable on light QGIS themes
    color = _PLAIN_DARK if dark else _PLAIN_LIGHT
    ground = _PLAIN_GROUND_DARK if dark else _PLAIN_GROUND_LIGHT
    _paint_panel(label, color, ground)
    return color


def _paint_panel(label: QLabel, color: str, ground: str) -> None:
    label.setStyleSheet(
        "QLabel {"
        f" color: {color}; background: {ground};"
        f" border-radius: 6px; padding: 6px 8px; {font_css()}"
        "}"
    )


def _rtl_html(text: str, color: str | None) -> str:
    return _message_html(text, color, base_ltr=not is_rtl())


def _message_html(text: str, color: str | None, *, base_ltr: bool) -> str:
    style = f' style="color: {color};"' if color else ""
    if base_ltr:
        safe = html.escape(text).replace("\n", "<br/>")
        return f'<div dir="ltr" align="left"{style}>{safe}</div>'
    body = _mixed_html_body(text)
    return f'<div dir="rtl" align="right"{style}>{body}</div>'


def _mixed_html_body(text: str) -> str:
    """Escape mixed Persian text and isolate Latin/number runs as LTR."""
    if not contains_rtl_letter(text):
        return html.escape(text).replace("\n", "<br/>")
    parts: list[str] = []
    for kind, chunk in iter_bidi_chunks(text):
        safe = html.escape(chunk).replace("\n", "<br/>")
        if kind == "ltr":
            parts.append(f'<span dir="ltr">{safe}</span>')
        else:
            parts.append(safe)
    return "".join(parts)


def apply_message_color(label: QLabel) -> None:
    """Paint a status or warning label red, lighter on a dark theme."""
    label.setStyleSheet(
        f"color: {message_color(label)}; background: transparent; {font_css()}"
    )


def message_label_qss(widget: QWidget) -> str:
    """Stylesheet that colors warning text inside a dialog, not its buttons."""
    return f"QLabel {{ color: {message_color(widget)}; {font_css()} }}"


def _window_is_dark(widget: QWidget) -> bool:
    window = widget.palette().color(QPalette.ColorRole.Window)
    return window.lightness() < 140


def bind_direction(
    widget: QWidget,
    default: str,
    top: bool = False,
    rtl_if_present: bool = False,
) -> None:
    """Follow the text as the user types. Empty text uses ``default``.

    ``rtl_if_present`` keeps a Persian request right-aligned even after an
    English word appears in the same text.
    """

    def sync(*_args: object) -> None:
        reader = getattr(widget, "toPlainText", None)
        if not callable(reader):
            reader = getattr(widget, "text", None)
        text = reader() if callable(reader) else ""
        if rtl_if_present and text.strip() and contains_rtl_letter(text):
            _pin(widget, Qt.LayoutDirection.RightToLeft, top)
            return
        if rtl_if_present and text.strip():
            _pin(widget, Qt.LayoutDirection.LeftToRight, top)
            return
        if not text.strip() and default != "ltr":
            _pin(widget, ui_layout_direction(), top)
            return
        apply_widget_direction(widget, text, default=default, top=top)

    widget.textChanged.connect(sync)
    widget.setProperty("geoSyncDirection", True)
    sync()


def refresh_direction(widget: QWidget) -> None:
    """Re-apply text direction after the interface language changes."""
    if not widget.property("geoSyncDirection"):
        return
    if callable(getattr(widget, "toPlainText", None)):
        widget.textChanged.emit()
        return
    widget.textChanged.emit(widget.text())


def _pin(widget: QWidget, direction: Qt.LayoutDirection, top: bool) -> None:
    horizontal = (
        Qt.AlignmentFlag.AlignRight
        if direction == Qt.LayoutDirection.RightToLeft
        else Qt.AlignmentFlag.AlignLeft
    )
    widget.setLayoutDirection(direction)
    _set_alignment(widget, horizontal, top)
    _apply_document_direction(widget, direction)


def _apply_document_direction(widget: QWidget, direction: Qt.LayoutDirection) -> None:
    reader = getattr(widget, "document", None)
    if not callable(reader):
        return
    document = reader()
    if document is None:
        return
    option = document.defaultTextOption()
    if option.textDirection() == direction:
        return
    option.setTextDirection(direction)
    option.setAlignment(
        Qt.AlignmentFlag.AlignRight
        if direction == Qt.LayoutDirection.RightToLeft
        else Qt.AlignmentFlag.AlignLeft
    )
    document.setDefaultTextOption(option)


def _set_alignment(widget: QWidget, horizontal: Qt.AlignmentFlag, top: bool) -> None:
    setter = getattr(widget, "setAlignment", None)
    reader = getattr(widget, "alignment", None)
    if not callable(setter) or not callable(reader):
        return
    vertical = Qt.AlignmentFlag.AlignTop if top else Qt.AlignmentFlag.AlignVCenter
    desired = horizontal | vertical
    if reader() != desired:
        setter(desired)
