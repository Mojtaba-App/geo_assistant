"""Animated bar for a running connection test or generation request."""

import math
import time

from qgis.PyQt.QtCore import QRectF, QTimer, pyqtSignal
from qgis.PyQt.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPalette
from qgis.PyQt.QtWidgets import QSizePolicy, QWidget


class BusyBar(QWidget):
    """Rounded bar. A known byte ratio fills from the right; otherwise it sweeps."""

    elapsedSeconds = pyqtSignal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._ratio = -1.0
        self._phase = 0.0
        self._started = 0.0
        self._shown_seconds = 0
        self._timer = QTimer(self)
        self._timer.setInterval(32)
        self._timer.timeout.connect(self._advance)
        self.setFixedHeight(16)
        self.setVisible(False)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def start(self) -> None:
        """Show an indeterminate sweep."""
        self._ratio = -1.0
        self._phase = 0.0
        self._started = time.monotonic()
        self._shown_seconds = 0
        self.setVisible(True)
        if not self._timer.isActive():
            self._timer.start()
        self.update()

    def set_ratio(self, ratio: float) -> None:
        """Fill ``ratio`` from the right. A negative value returns to the sweep."""
        self._ratio = ratio
        self.setVisible(True)
        if not self._timer.isActive():
            self._timer.start()
        self.update()

    def elapsed(self) -> int:
        """Whole seconds since ``start``, or zero when the bar is hidden."""
        if not self.isVisible() or self._started <= 0:
            return 0
        return int(time.monotonic() - self._started)

    def stop(self) -> None:
        """Hide the bar and stop its animation."""
        self._timer.stop()
        self._ratio = -1.0
        self.setVisible(False)

    def _advance(self) -> None:
        self._phase = (self._phase + 0.015) % 1.0
        whole = self.elapsed()
        if whole != self._shown_seconds:
            self._shown_seconds = whole
            self.elapsedSeconds.emit(whole)
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(self.rect().adjusted(1, 3, -2, -3))
        radius = rect.height() / 2
        track = QPainterPath()
        track.addRoundedRect(rect, radius, radius)
        dark = _window_is_dark(self)
        painter.fillPath(track, QColor("#243038" if dark else "#d5e4ea"))
        painter.setClipPath(track)
        fill = _fill_rect(rect, self._ratio, self._phase)
        gradient = QLinearGradient(fill.topLeft(), fill.topRight())
        gradient.setColorAt(0.0, QColor("#1de9b6" if dark else "#00695c"))
        gradient.setColorAt(1.0, QColor("#26c6da" if dark else "#00838f"))
        painter.fillRect(fill, gradient)
        _paint_sheen(painter, fill, self._phase, dark)
        painter.end()


def _fill_rect(track: QRectF, ratio: float, phase: float) -> QRectF:
    if ratio >= 0:
        span = track.width() * min(1.0, ratio)
        return QRectF(track.right() - span, track.top(), span, track.height())
    span = track.width() * 0.34
    travel = max(0.0, track.width() - span)
    ping = (1 - math.cos(phase * math.tau)) / 2
    left = track.right() - span - travel * ping
    return QRectF(left, track.top(), span, track.height())


def _paint_sheen(painter: QPainter, fill: QRectF, phase: float, dark: bool) -> None:
    if fill.width() < 4:
        return
    center = fill.left() + fill.width() * ((phase * 1.5) % 1.0)
    sheen = QLinearGradient(center - 14, 0, center + 14, 0)
    alpha = 46 if dark else 110
    sheen.setColorAt(0.0, QColor(255, 255, 255, 0))
    sheen.setColorAt(0.5, QColor(255, 255, 255, alpha))
    sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
    painter.fillRect(fill, sheen)


def _window_is_dark(widget: QWidget) -> bool:
    window = widget.palette().color(QPalette.ColorRole.Window)
    return window.lightness() < 140
