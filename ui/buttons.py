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
    "apply_all": QStyle.StandardPixmap.SP_ArrowForward,
    "history": QStyle.StandardPixmap.SP_FileDialogListView,
    "refine": QStyle.StandardPixmap.SP_DialogResetButton,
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
    "apply_all": "#283593",
    "history": "#455a64",
    "refine": "#006064",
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
    "apply_all": "#9fa8da",
    "history": "#cfd8dc",
    "refine": "#80deea",
}
_PRIMARY_ROLES = frozenset({"generate"})


def style_button(button: QPushButton, role: str) -> None:
    """Give one button a role icon and a theme-aware text color."""
    pixmap = _ICONS.get(role, QStyle.StandardPixmap.SP_FileIcon)
    button.setIcon(button.style().standardIcon(pixmap))
    button.setProperty("geoRole", role)
    color = _color(button, role)
    if role in _PRIMARY_ROLES:
        fill = _primary_fill(button)
        button.setStyleSheet(
            "QPushButton {"
            f" color: {color}; font-weight: 700; padding: 4px 8px;"
            f" border: 1px solid {color}; border-radius: 6px;"
            f" background-color: {fill}; {font_css()}"
            "}"
            "QPushButton:disabled { opacity: 0.55; }"
        )
    else:
        button.setStyleSheet(
            f"QPushButton {{ color: {color}; font-weight: 600; {font_css()} }}"
        )
    button.setCursor(Qt.CursorShape.PointingHandCursor)


def _primary_fill(widget: QWidget) -> str:
    window = widget.palette().color(QPalette.ColorRole.Window)
    return "rgba(74, 20, 140, 0.12)" if window.lightness() >= 140 else "rgba(206, 147, 216, 0.18)"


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
