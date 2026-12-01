"""Request editor whose Persian example stays on the right while the box is empty."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPainter, QPalette
from qgis.PyQt.QtWidgets import QPlainTextEdit, QWidget

from ..core.i18n import is_rtl


class PromptEdit(QPlainTextEdit):
    """Editor that paints its placeholder on the side of the active language."""

    def __init__(self, hint: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._hint = hint

    def set_hint(self, hint: str) -> None:
        """Replace the empty-box example and repaint it."""
        self._hint = hint
        self.viewport().update()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if self.toPlainText() or not self._hint:
            return
        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        painter.setPen(self.palette().color(QPalette.ColorRole.PlaceholderText))
        margin = int(self.document().documentMargin())
        area = (
            self.viewport().rect().adjusted(margin + 2, margin, -(margin + 2), -margin)
        )
        side = Qt.AlignmentFlag.AlignRight if is_rtl() else Qt.AlignmentFlag.AlignLeft
        flags = side | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap
        painter.drawText(area, int(flags), self._hint)
        painter.end()
