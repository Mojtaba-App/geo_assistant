"""Compact painted bar/pie icons (QStyle has no chart glyphs)."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QIcon, QPainter, QPen, QPixmap


def chart_icon(kind: str, ratio: float = 1.0) -> QIcon:
    """Return a sharp HiDPI icon for ``bar`` or ``pie``."""
    if kind not in {"bar", "pie"}:
        raise ValueError(f"unknown chart icon: {kind}")
    scale = max(1, int(round(ratio))) if ratio else 1
    size = 16 * scale
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    pixmap.setDevicePixelRatio(float(scale))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    if kind == "bar":
        _paint_bar_icon(painter, size)
    else:
        _paint_pie_icon(painter, size)
    painter.end()
    return QIcon(pixmap)


def _paint_bar_icon(painter: QPainter, size: int) -> None:
    color = QColor("#0F6A6A")
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    # Three ascending bars.
    gap = max(1, size // 10)
    base = size - gap * 2
    widths = max(2, (size - gap * 4) // 3)
    heights = (base * 0.35, base * 0.6, base * 0.9)
    x = gap
    for height in heights:
        y = size - gap - height
        painter.drawRoundedRect(int(x), int(y), widths, int(height), 1, 1)
        x += widths + gap


def _paint_pie_icon(painter: QPainter, size: int) -> None:
    margin = max(1, size // 10)
    rect_size = size - 2 * margin
    from qgis.PyQt.QtCore import QRect

    pie = QRect(margin, margin, rect_size, rect_size)
    painter.setPen(QPen(QColor("#F7F9FC"), max(1, size // 16)))
    painter.setBrush(QColor("#1D4E89"))
    painter.drawPie(pie, 90 * 16, 140 * 16)
    painter.setBrush(QColor("#B45309"))
    painter.drawPie(pie, (90 + 140) * 16, 110 * 16)
    painter.setBrush(QColor("#0F6A6A"))
    painter.drawPie(pie, (90 + 250) * 16, 110 * 16)
    hole = max(3, rect_size // 3)
    painter.setBrush(QColor("#F7F9FC"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(
        margin + (rect_size - hole) // 2,
        margin + (rect_size - hole) // 2,
        hole,
        hole,
    )
