"""Centered two-step guide: 1 ....... 2 with bilingual button captions."""

from __future__ import annotations

from qgis.PyQt.QtCore import QRectF, QSize, Qt
from qgis.PyQt.QtGui import QColor, QFont, QPainter, QPen
from qgis.PyQt.QtWidgets import QSizePolicy, QWidget

from ..core.i18n import text
from ..core.step_state import step_tones
from .bidi import _window_is_dark
from .typeface import apply_plugin_font, heading_font


class StepBar(QWidget):
    """Show Generate as 1 and the tab action as 2, joined by a dotted line."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("geoAssistantStepBar")
        self._generated = False
        self._completed = False
        self._step2_key = "button.run"
        self.setMinimumHeight(46)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        apply_plugin_font(self)
        self.retranslate()

    def set_progress(self, *, generated: bool, completed: bool) -> None:
        self._generated = bool(generated)
        self._completed = bool(completed)
        self.update()

    def set_step2_key(self, key: str) -> None:
        self._step2_key = key
        self.retranslate()

    def retranslate(self) -> None:
        self._caption1 = text("button.generate")
        self._caption2 = text(self._step2_key)
        tip = text(
            "step.tip",
            first=self._caption1,
            second=self._caption2,
        )
        self.setToolTip(tip)
        self.setAccessibleName(f"1 {self._caption1}  2 {self._caption2}")
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(220, 48)

    def paintEvent(self, _event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        tone1, tone2 = step_tones(self._generated, self._completed)
        dark = _window_is_dark(self)
        width = self.width()
        height = self.height()
        cy = 16.0
        radius = 11.0
        gap = min(118.0, max(72.0, width * 0.28))
        cx1 = width / 2.0 - gap / 2.0
        cx2 = width / 2.0 + gap / 2.0
        self._draw_dots(painter, cx1 + radius + 4, cx2 - radius - 4, cy, dark, tone1)
        self._draw_step(painter, cx1, cy, radius, "1", tone1, dark)
        self._draw_step(painter, cx2, cy, radius, "2", tone2, dark)
        caption_font = heading_font(max(8, self.font().pointSize() - 1))
        painter.setFont(caption_font)
        self._draw_caption(painter, cx1, height, self._caption1, tone1, dark)
        self._draw_caption(painter, cx2, height, self._caption2, tone2, dark)
        painter.end()

    def _draw_dots(
        self,
        painter: QPainter,
        x1: float,
        x2: float,
        y: float,
        dark: bool,
        tone1: str,
    ) -> None:
        if tone1 == "done":
            color = QColor("#66bb6a") if dark else QColor("#2e7d32")
        else:
            color = QColor("#78909c") if dark else QColor("#90a4ae")
        pen = QPen(color)
        pen.setWidth(2)
        pen.setStyle(Qt.PenStyle.DotLine)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(int(x1), int(y), int(x2), int(y))

    def _draw_step(
        self,
        painter: QPainter,
        cx: float,
        cy: float,
        radius: float,
        number: str,
        tone: str,
        dark: bool,
    ) -> None:
        fill, ink, ring, _caption = _tone_colors(tone, dark)
        painter.setBrush(fill)
        painter.setPen(QPen(ring, 2))
        painter.drawEllipse(QRectF(cx - radius, cy - radius, radius * 2, radius * 2))
        font = QFont(self.font())
        font.setBold(True)
        font.setPointSize(max(9, self.font().pointSize()))
        painter.setFont(font)
        painter.setPen(ink)
        painter.drawText(
            QRectF(cx - radius, cy - radius, radius * 2, radius * 2),
            int(Qt.AlignmentFlag.AlignCenter),
            number,
        )

    def _draw_caption(
        self,
        painter: QPainter,
        cx: float,
        height: float,
        caption: str,
        tone: str,
        dark: bool,
    ) -> None:
        _fill, _ink, _ring, caption_ink = _tone_colors(tone, dark)
        painter.setPen(caption_ink)
        painter.drawText(
            QRectF(cx - 58, 30, 116, height - 30),
            int(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop),
            caption,
        )


def _tone_colors(tone: str, dark: bool) -> tuple[QColor, QColor, QColor, QColor]:
    """Return fill, number ink, ring, and caption ink."""
    if tone == "done":
        if dark:
            return (
                QColor("#1b4332"),
                QColor("#d8f3dc"),
                QColor("#74c69d"),
                QColor("#b7e4c7"),
            )
        return (
            QColor("#d8f3dc"),
            QColor("#1b4332"),
            QColor("#2d6a4f"),
            QColor("#1b4332"),
        )
    if tone == "current":
        if dark:
            return (
                QColor("#1a237e"),
                QColor("#e8eaf6"),
                QColor("#9fa8da"),
                QColor("#c5cae9"),
            )
        return (
            QColor("#e8eaf6"),
            QColor("#1a237e"),
            QColor("#3949ab"),
            QColor("#1a237e"),
        )
    if dark:
        return (
            QColor("#37474f"),
            QColor("#90a4ae"),
            QColor("#546e7a"),
            QColor("#90a4ae"),
        )
    return (
        QColor("#eceff1"),
        QColor("#78909c"),
        QColor("#cfd8dc"),
        QColor("#78909c"),
    )
