"""Compact plugin version label shared by the dock header and Help."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPalette
from qgis.PyQt.QtWidgets import QLabel, QSizePolicy, QWidget

from ..core.i18n import is_rtl, text
from ..core.packaging import plugin_version
from .bidi import rtl_tooltip, ui_layout_direction
from .typeface import apply_plugin_font, font_css


class VersionLabel(QLabel):
    """Selectable version tag. Chrome shows ``vX.Y.Z``; Help shows a caption."""

    def __init__(
        self,
        *,
        kind: str = "chrome",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        if kind not in {"chrome", "caption"}:
            raise ValueError(f"unknown version label kind: {kind}")
        self._kind = kind
        self.setObjectName(
            "geoAssistantVersionChrome"
            if kind == "chrome"
            else "geoAssistantVersionCaption"
        )
        self.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.setCursor(Qt.CursorShape.IBeamCursor)
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)
        apply_plugin_font(self)
        self.retranslate()

    def retranslate(self) -> None:
        """Refresh wording for the active language; digits stay ASCII."""
        version = plugin_version()
        if self._kind == "chrome":
            self.setText(f"v{version}")
        else:
            self.setText(text("version.label", version=version))
        tip = f"{text('version.label', version=version)}\n{text('version.tip')}"
        self.setToolTip(rtl_tooltip(tip))
        self.setLayoutDirection(ui_layout_direction())
        if self._kind == "caption":
            self.setAlignment(
                Qt.AlignmentFlag.AlignRight
                if is_rtl()
                else Qt.AlignmentFlag.AlignLeft
            )
        else:
            self.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        muted = self.palette().color(QPalette.ColorRole.PlaceholderText).name()
        pad = "0px 2px" if self._kind == "chrome" else "2px 2px 0px 2px"
        self.setStyleSheet(
            "QLabel {"
            f" color: {muted}; background: transparent;"
            f" padding: {pad}; {font_css()}"
            "}"
        )
