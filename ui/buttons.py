"""Icons and distinct colors for the dock buttons."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPalette
from qgis.PyQt.QtWidgets import QPushButton, QStyle, QWidget

from .typeface import font_css

_ICONS = {
    "test": QStyle.StandardPixmap.SP_BrowserReload,
    "save": QStyle.StandardPixmap.SP_DialogSaveButton,
    "generate": QStyle.StandardPixmap.SP_FileDialogContentsView,
    "run": QStyle.StandardPixmap.SP_MediaPlay,
    "copy": QStyle.StandardPixmap.SP_DialogOpenButton,
    "clear": QStyle.StandardPixmap.SP_TrashIcon,
    "cancel": QStyle.StandardPixmap.SP_DialogCancelButton,
    "filter": QStyle.StandardPixmap.SP_DialogApplyButton,
    "toolbox": QStyle.StandardPixmap.SP_DirIcon,
}
_LIGHT = {
    "test": "#0d47a1",
    "save": "#1b5e20",
    "generate": "#4a148c",
    "run": "#e65100",
    "copy": "#37474f",
    "clear": "#b71c1c",
    "cancel": "#b71c1c",
    "filter": "#00695c",
    "toolbox": "#01579b",
}
_DARK = {
    "test": "#90caf9",
    "save": "#a5d6a7",
    "generate": "#ce93d8",
    "run": "#ffcc80",
    "copy": "#eceff1",
    "clear": "#ef9a9a",
    "cancel": "#ef9a9a",
    "filter": "#80cbc4",
    "toolbox": "#81d4fa",
}


def style_button(button: QPushButton, role: str) -> None:
    """Give one button a role icon and a theme-aware text color."""
    pixmap = _ICONS.get(role, QStyle.StandardPixmap.SP_FileIcon)
    button.setIcon(button.style().standardIcon(pixmap))
    button.setProperty("geoRole", role)
    color = _color(button, role)
    button.setStyleSheet(
        f"QPushButton {{ color: {color}; font-weight: 600; {font_css()} }}"
    )
    button.setCursor(Qt.CursorShape.PointingHandCursor)


def restyle_buttons(root: QWidget) -> None:
    """Recolor buttons after a theme change."""
    for button in root.findChildren(QPushButton):
        role = button.property("geoRole")
        if isinstance(role, str) and role:
            style_button(button, role)


def _color(widget: QWidget, role: str) -> str:
    window = widget.palette().color(QPalette.ColorRole.Window)
    palette = _DARK if window.lightness() < 140 else _LIGHT
    return palette.get(role, palette["copy"])
