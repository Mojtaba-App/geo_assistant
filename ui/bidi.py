"""Apply Persian right-to-left and English left-to-right direction."""

import html

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPalette
from qgis.PyQt.QtWidgets import QLabel, QWidget

from ..utils.text import first_strong_direction

_RED_DARK = "#ff8a80"
_RED_LIGHT = "#c62828"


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


def align_persian(widget: QWidget, top: bool = False) -> None:
    """Pin Persian copy to the right, including help text that cites an English word."""
    widget.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    _set_alignment(widget, Qt.AlignmentFlag.AlignRight, top)


def rtl_tooltip(text: str) -> str:
    """Rich-text tooltip so Persian help is right-aligned on a left-to-right desktop."""
    safe = html.escape(text).replace("\n", "<br/>")
    return f'<div dir="rtl" align="right">{safe}</div>'


def apply_message_color(label: QLabel) -> None:
    """Paint a status or warning label red, lighter on a dark theme."""
    color = _RED_DARK if _window_is_dark(label) else _RED_LIGHT
    label.setStyleSheet(f"color: {color}; background: transparent;")


def message_label_qss(widget: QWidget) -> str:
    """Stylesheet that colors warning text inside a dialog, not its buttons."""
    color = _RED_DARK if _window_is_dark(widget) else _RED_LIGHT
    return f"QLabel {{ color: {color}; }}"


def _window_is_dark(widget: QWidget) -> bool:
    window = widget.palette().color(QPalette.ColorRole.Window)
    return window.lightness() < 140


def bind_direction(widget: QWidget, default: str, top: bool = False) -> None:
    """Follow the text as the user types. Empty text uses ``default``."""

    def sync(*_args: object) -> None:
        reader = getattr(widget, "toPlainText", None)
        if not callable(reader):
            reader = getattr(widget, "text", None)
        text = reader() if callable(reader) else ""
        apply_widget_direction(widget, text, default=default, top=top)

    widget.textChanged.connect(sync)
    sync()


def _set_alignment(widget: QWidget, horizontal: Qt.AlignmentFlag, top: bool) -> None:
    setter = getattr(widget, "setAlignment", None)
    reader = getattr(widget, "alignment", None)
    if not callable(setter) or not callable(reader):
        return
    vertical = Qt.AlignmentFlag.AlignTop if top else Qt.AlignmentFlag.AlignVCenter
    desired = horizontal | vertical
    if reader() != desired:
        setter(desired)
