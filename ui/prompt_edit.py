"""Request editor whose Persian example stays on the right while the box is empty."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPainter, QPalette
from qgis.PyQt.QtWidgets import QPlainTextEdit, QWidget


class PromptEdit(QPlainTextEdit):
    """Plain editor that draws its own right-aligned placeholder."""

    def __init__(self, hint: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._hint = hint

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
        flags = (
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignTop
            | Qt.TextFlag.TextWordWrap
        )
        painter.drawText(area, int(flags), self._hint)
        painter.end()
