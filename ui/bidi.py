"""Apply Persian right-to-left and English left-to-right direction."""

import html

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPalette
from qgis.PyQt.QtWidgets import QLabel, QWidget

from ..utils.text import contains_rtl_letter, first_strong_direction

_RED_DARK = "#ffb4ab"
_RED_LIGHT = "#991b1b"
_GUIDE_DARK = "#d7e6ff"
_GUIDE_LIGHT = "#0c3f78"
_GUIDE_GROUND_DARK = "#1b2838"
_GUIDE_GROUND_LIGHT = "#e7f0fb"
_OK_DARK = "#b9f6ca"
_OK_LIGHT = "#0b6b3a"
_OK_GROUND_DARK = "#143024"
_OK_GROUND_LIGHT = "#e7f6ee"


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
    """Pin Persian copy to the right, including help text that cites an English word."""
    widget.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    _set_alignment(widget, Qt.AlignmentFlag.AlignRight, top)
    _apply_document_direction(widget, Qt.LayoutDirection.RightToLeft)


def set_rtl_label(
    label: QLabel, text: str, top: bool = False, color: str | None = None
) -> None:
    """Show a Persian sentence right-aligned, even when the desktop is left to right."""
    label.setTextFormat(Qt.TextFormat.RichText)
    label.setText(_rtl_html(text, color))
    align_persian(label, top=top)


def rtl_tooltip(text: str) -> str:
    """Rich-text tooltip so Persian help is right-aligned on a left-to-right desktop."""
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
    if tone == "alert":
        color = _RED_DARK if dark else _RED_LIGHT
    else:
        color = label.palette().color(QPalette.ColorRole.WindowText).name()
    label.setStyleSheet(f"color: {color}; background: transparent;")
    return color


def _paint_panel(label: QLabel, color: str, ground: str) -> None:
    label.setStyleSheet(
        "QLabel {"
        f" color: {color}; background: {ground};"
        " border-radius: 6px; padding: 6px 8px;"
        "}"
    )


def _rtl_html(text: str, color: str | None) -> str:
    safe = html.escape(text).replace("\n", "<br/>")
    style = f' style="color: {color};"' if color else ""
    return f'<div dir="rtl" align="right"{style}>{safe}</div>'


def apply_message_color(label: QLabel) -> None:
    """Paint a status or warning label red, lighter on a dark theme."""
    label.setStyleSheet(f"color: {message_color(label)}; background: transparent;")


def message_label_qss(widget: QWidget) -> str:
    """Stylesheet that colors warning text inside a dialog, not its buttons."""
    return f"QLabel {{ color: {message_color(widget)}; }}"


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
        if rtl_if_present and (not text.strip() or contains_rtl_letter(text)):
            widget.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            _set_alignment(widget, Qt.AlignmentFlag.AlignRight, top)
            _apply_document_direction(widget, Qt.LayoutDirection.RightToLeft)
            return
        if rtl_if_present:
            widget.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            _set_alignment(widget, Qt.AlignmentFlag.AlignLeft, top)
            _apply_document_direction(widget, Qt.LayoutDirection.LeftToRight)
            return
        apply_widget_direction(widget, text, default=default, top=top)

    widget.textChanged.connect(sync)
    sync()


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
