"""In-plugin help tab: clear steps from setup to run, with no secrets."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget

from ..core.help_guide import help_html
from ..core.i18n import is_rtl, text
from .bidi import ui_layout_direction
from .typeface import apply_plugin_font, font_css, heading_font
from .version_label import VersionLabel


class HelpPanel(QWidget):
    """Scrollable guide that follows the active interface language."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("geoAssistantHelp")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        self._intro = QLabel()
        self._intro.setObjectName("geoAssistantHelpIntro")
        self._intro.setWordWrap(True)
        self._intro.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        layout.addWidget(self._intro)

        self._body = QLabel()
        self._body.setObjectName("geoAssistantHelpBody")
        self._body.setWordWrap(True)
        self._body.setTextFormat(Qt.TextFormat.RichText)
        self._body.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        self._body.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeading
        )

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(self._body)
        layout.addWidget(scroll, 1)

        self._version = VersionLabel(kind="caption")
        layout.addWidget(self._version, 0, Qt.AlignmentFlag.AlignLeading)

        apply_plugin_font(self)
        self.retranslate()

    def retranslate(self) -> None:
        """Rebuild the guide for the active language."""
        self.setLayoutDirection(ui_layout_direction())
        self._intro.setText(text("help.intro"))
        self._intro.setFont(heading_font(self.font().pointSize()))
        self._intro.setLayoutDirection(ui_layout_direction())
        self._intro.setAlignment(
            Qt.AlignmentFlag.AlignRight if is_rtl() else Qt.AlignmentFlag.AlignLeft
        )
        self._body.setLayoutDirection(ui_layout_direction())
        css = font_css()
        self._body.setText(help_html(font_css=css))
        self._body.setStyleSheet(f"QLabel {{ {css} padding: 4px 2px; }}")
        self._version.retranslate()
