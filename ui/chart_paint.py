"""Paint bar and pie charts with QPainter (no QtCharts dependency)."""

from __future__ import annotations

from qgis.PyQt.QtCore import QRectF, Qt
from qgis.PyQt.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QImage,
    QPainter,
    QPen,
)

from ..core.chart_series import ChartSeries, pie_slices
from ..core.i18n import is_rtl
from .typeface import report_font

_PALETTE = (
    "#0F6A6A",
    "#1D4E89",
    "#B45309",
    "#9F1239",
    "#4338CA",
    "#047857",
    "#A16207",
    "#0E7490",
    "#7C2D12",
    "#334155",
)


def chart_size(series: ChartSeries, kind: str) -> tuple[int, int]:
    """Grow the canvas so full field names stay readable."""
    longest = max((len(p.label) for p in series.points), default=8)
    n = max(len(series.points), 1)
    width = 760
    if longest > 24:
        width = min(1080, 720 + (longest - 24) * 7)
    if kind == "bar":
        height = max(420, 110 + n * 34)
    else:
        height = max(420, 120 + n * 24)
    return width, height


def render_chart(
    series: ChartSeries,
    kind: str,
    *,
    width: int | None = None,
    height: int | None = None,
    pixel_ratio: float = 1.0,
) -> QImage:
    """Return a HiDPI image for ``bar`` or ``pie``."""
    if kind not in {"bar", "pie"}:
        raise ValueError(f"unknown chart kind: {kind}")
    auto_w, auto_h = chart_size(series, kind)
    width = int(width or auto_w)
    height = int(height or auto_h)
    scale = max(1.0, float(pixel_ratio or 1.0))
    image = QImage(
        max(1, int(width * scale)),
        max(1, int(height * scale)),
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.fill(QColor("#F7F9FC"))
    image.setDevicePixelRatio(scale)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    font = report_font(11)
    painter.setFont(font)
    title = _title(series, kind)
    margin = 16.0
    title_rect = QRectF(margin, 10.0, width - 2 * margin, 28.0)
    painter.setPen(QColor("#1E293B"))
    title_font = QFont(font)
    title_font.setBold(True)
    title_font.setPointSize(max(11, font.pointSize() + 1))
    painter.setFont(title_font)
    align = Qt.AlignmentFlag.AlignRight if is_rtl() else Qt.AlignmentFlag.AlignLeft
    painter.drawText(
        title_rect,
        int(align | Qt.AlignmentFlag.AlignVCenter),
        title,
    )
    painter.setFont(font)
    footer = _footer_lines(series)
    footer_h = 18.0 * len(footer) + 12.0
    body = QRectF(margin, 42.0, width - 2 * margin, height - 42.0 - footer_h)
    if kind == "bar":
        _paint_bar(painter, series, body, font)
    else:
        _paint_pie(painter, series, body, font)
    note_font = QFont(font)
    note_font.setPointSize(max(9, font.pointSize() - 1))
    painter.setFont(note_font)
    y = height - footer_h + 4.0
    painter.setPen(QColor("#64748B"))
    for index, line in enumerate(footer):
        painter.drawText(
            QRectF(margin, y + index * 18.0, width - 2 * margin, 16.0),
            int(align | Qt.AlignmentFlag.AlignVCenter),
            line,
        )
    painter.end()
    return image


def _title(series: ChartSeries, kind: str) -> str:
    from ..core.i18n import text

    base = text("chart.bar_title" if kind == "bar" else "chart.pie_title")
    symbol = _unit_symbol(series.unit_code)
    if symbol:
        return f"{base} ({symbol})"
    return base


def _truncated_note() -> str:
    from ..core.i18n import text

    return text("chart.truncated")


def _footer_lines(series: ChartSeries) -> list[str]:
    """Abbreviation key once under the chart (also baked into PNG)."""
    from ..core.i18n import text

    lines = [text("chart.unit.legend")]
    if series.truncated:
        lines.append(_truncated_note())
    return lines


def _unit_symbol(code: str) -> str:
    from ..core.i18n import text

    if not code:
        return ""
    key = f"chart.unit.{code}"
    symbol = text(key)
    return "" if symbol == key else symbol


def _format_value(value: float, unit_code: str = "") -> str:
    number = _format_number(value)
    symbol = _unit_symbol(unit_code)
    if not symbol:
        return number
    return f"{number} {symbol}"


def _paint_bar(
    painter: QPainter, series: ChartSeries, area: QRectF, font: QFont
) -> None:
    rtl = is_rtl()
    metrics = QFontMetrics(font)
    longest = max((metrics.horizontalAdvance(p.label) for p in series.points), default=40)
    label_width = min(area.width() * 0.48, max(96.0, longest + 8))
    sample = _format_value(
        max(series.points, key=lambda item: abs(item.value)).value,
        series.unit_code,
    )
    value_width = max(72.0, metrics.horizontalAdvance(sample) + 10.0)
    gap = 6.0
    n = len(series.points)
    row_h = min(40.0, max(22.0, (area.height() - gap * (n - 1)) / max(n, 1)))
    max_abs = max(abs(p.value) for p in series.points) or 1.0
    chart_left = area.left() + (label_width + 8 if not rtl else value_width + 8)
    chart_right = area.right() - (value_width + 8 if not rtl else label_width + 8)
    chart_width = max(40.0, chart_right - chart_left)
    wrap = int(
        Qt.TextFlag.TextWordWrap
        | (Qt.AlignmentFlag.AlignRight if rtl else Qt.AlignmentFlag.AlignLeft)
        | Qt.AlignmentFlag.AlignVCenter
    )

    for index, point in enumerate(series.points):
        y = area.top() + index * (row_h + gap)
        row = QRectF(area.left(), y, area.width(), row_h)
        color = QColor(_PALETTE[index % len(_PALETTE)])
        label_rect = QRectF(
            row.right() - label_width if rtl else row.left(),
            y,
            label_width,
            row_h,
        )
        value_rect = QRectF(
            row.left() if rtl else row.right() - value_width,
            y,
            value_width,
            row_h,
        )
        painter.setPen(QColor("#334155"))
        painter.drawText(label_rect, wrap, point.label)
        bar_w = chart_width * (abs(point.value) / max_abs)
        if rtl:
            bar = QRectF(chart_right - bar_w, y + 3.0, bar_w, row_h - 6.0)
        else:
            bar = QRectF(chart_left, y + 3.0, bar_w, row_h - 6.0)
        painter.fillRect(bar, color)
        painter.setPen(QColor("#0F172A"))
        painter.drawText(
            value_rect,
            int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            _format_value(point.value, series.unit_code),
        )


def _paint_pie(
    painter: QPainter, series: ChartSeries, area: QRectF, font: QFont
) -> None:
    rtl = is_rtl()
    metrics = QFontMetrics(font)
    longest = max((metrics.horizontalAdvance(p.label) for p in series.points), default=40)
    legend_w = min(area.width() * 0.46, max(180.0, longest + 92))
    if rtl:
        pie_area = QRectF(area.left(), area.top(), area.width() - legend_w - 12, area.height())
        legend_area = QRectF(area.right() - legend_w, area.top(), legend_w, area.height())
    else:
        pie_area = QRectF(
            area.left() + legend_w + 12,
            area.top(),
            area.width() - legend_w - 12,
            area.height(),
        )
        legend_area = QRectF(area.left(), area.top(), legend_w, area.height())

    side = min(pie_area.width(), pie_area.height()) - 8
    pie = QRectF(
        pie_area.center().x() - side / 2,
        pie_area.center().y() - side / 2,
        side,
        side,
    )
    values = [p.value for p in series.points]
    slices = pie_slices(values)
    total = series.total() or 1.0
    for index, (start, span) in enumerate(slices):
        color = QColor(_PALETTE[index % len(_PALETTE)])
        painter.setBrush(color)
        painter.setPen(QPen(QColor("#F7F9FC"), 2))
        painter.drawPie(pie, int(start * 16), int(span * 16))

    hole = QRectF(
        pie.center().x() - side * 0.22,
        pie.center().y() - side * 0.22,
        side * 0.44,
        side * 0.44,
    )
    painter.setBrush(QColor("#F7F9FC"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(hole)
    painter.setPen(QColor("#0F172A"))
    painter.drawText(
        hole,
        int(Qt.AlignmentFlag.AlignCenter),
        _format_value(total, series.unit_code),
    )

    n = max(len(series.points), 1)
    row_h = max(20.0, min(32.0, legend_area.height() / n))
    wrap = int(
        Qt.TextFlag.TextWordWrap
        | (Qt.AlignmentFlag.AlignRight if rtl else Qt.AlignmentFlag.AlignLeft)
        | Qt.AlignmentFlag.AlignVCenter
    )
    for index, point in enumerate(series.points):
        y = legend_area.top() + index * row_h
        swatch = QRectF(
            legend_area.right() - 12 if rtl else legend_area.left(),
            y + (row_h - 10) / 2,
            10,
            10,
        )
        painter.fillRect(swatch, QColor(_PALETTE[index % len(_PALETTE)]))
        value = _format_value(point.value, series.unit_code)
        text_rect = QRectF(
            legend_area.left() if rtl else legend_area.left() + 16,
            y,
            legend_area.width() - 18,
            row_h,
        )
        painter.setPen(QColor("#334155"))
        painter.drawText(text_rect, wrap, f"{point.label}  {value}")


def _format_number(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return f"{int(round(value)):,}"
    if abs(value) >= 100:
        return f"{value:,.1f}"
    return f"{value:,.2f}"
