"""Independent bar/pie actions for the run-result dialog (hidden until needed)."""

from __future__ import annotations

from qgis.PyQt.QtCore import QSize, Qt, pyqtSignal
from qgis.PyQt.QtWidgets import QHBoxLayout, QPushButton, QSizePolicy, QWidget

from ..core.chart_series import ChartSeries, series_from_text
from ..core.i18n import text
from .bidi import rtl_tooltip
from .buttons import style_button
from .chart_dialog import show_chart_dialog
from .chart_icons import chart_icon


class ChartBar(QWidget):
    """Icon-only bar/pie buttons. Visible only when a series is available."""

    reported = pyqtSignal(str, str)  # key, tone

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("geoAssistantChartBar")
        self._series: ChartSeries | None = None
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)

        self.bar_button = QPushButton()
        self.bar_button.setObjectName("chart_bar")
        self.bar_button.setAutoDefault(False)
        self.bar_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bar_button.setSizePolicy(
            QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed
        )
        style_button(self.bar_button, "toolbox")
        self.bar_button.clicked.connect(lambda: self._open("bar"))
        row.addWidget(self.bar_button)

        self.pie_button = QPushButton()
        self.pie_button.setObjectName("chart_pie")
        self.pie_button.setAutoDefault(False)
        self.pie_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pie_button.setSizePolicy(
            QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed
        )
        style_button(self.pie_button, "copy")
        self.pie_button.clicked.connect(lambda: self._open("pie"))
        row.addWidget(self.pie_button)
        row.addStretch(1)
        self.set_payload("")
        self.retranslate()

    def set_payload(self, payload: str) -> None:
        """Show this bar only when a safe numeric series can be built."""
        self._series = series_from_text(payload or "")
        has_bar = bool(self._series and self._series.supports_bar())
        has_pie = bool(self._series and self._series.supports_pie())
        self.bar_button.setVisible(has_bar)
        self.bar_button.setEnabled(has_bar)
        self.pie_button.setVisible(has_pie)
        self.pie_button.setEnabled(has_pie)
        self.setVisible(has_bar or has_pie)

    def retranslate(self) -> None:
        ratio = self.devicePixelRatioF()
        self.bar_button.setText("")
        self.bar_button.setIcon(chart_icon("bar", ratio))
        self.bar_button.setIconSize(QSize(16, 16))
        self.bar_button.setToolTip(rtl_tooltip(text("tip.chart.bar")))
        self.bar_button.setAccessibleName(text("chart.bar"))
        self.pie_button.setText("")
        self.pie_button.setIcon(chart_icon("pie", ratio))
        self.pie_button.setIconSize(QSize(16, 16))
        self.pie_button.setToolTip(rtl_tooltip(text("tip.chart.pie")))
        self.pie_button.setAccessibleName(text("chart.pie"))

    def _open(self, kind: str) -> None:
        series = self._series
        if series is None:
            self.reported.emit("chart.unavailable", "alert")
            return
        if kind == "bar" and not series.supports_bar():
            self.reported.emit("chart.unavailable", "alert")
            return
        if kind == "pie" and not series.supports_pie():
            self.reported.emit("chart.pie_requires_positive", "alert")
            return
        status = show_chart_dialog(self.window(), series, kind)
        if status == "chart.saved":
            self.reported.emit(status, "ok")
        elif status == "export.canceled":
            self.reported.emit(status, "plain")
        elif status:
            self.reported.emit(status, "alert")
