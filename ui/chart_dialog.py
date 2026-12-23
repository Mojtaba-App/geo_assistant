"""Modal chart preview for the run-result dialog only."""

from __future__ import annotations

from pathlib import Path

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QPixmap
from qgis.PyQt.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ..core.chart_series import ChartSeries
from ..core.i18n import text
from .bidi import rtl_tooltip, set_rtl_label, ui_layout_direction
from .buttons import style_button
from .chart_paint import chart_size, render_chart
from .typeface import apply_plugin_font


def show_chart_dialog(
    parent: QWidget | None,
    series: ChartSeries,
    kind: str,
) -> str:
    """Show bar/pie preview. Return a status catalog key (may be empty)."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(text("chart.dialog_title"))
    dialog.setLayoutDirection(ui_layout_direction())
    dialog.resize(760, 560)
    dialog.setMinimumSize(520, 400)
    apply_plugin_font(dialog)

    layout = QVBoxLayout(dialog)
    caption = QLabel()
    unit_key = f"chart.unit.{series.unit_code}" if series.unit_code else ""
    unit = text(unit_key) if unit_key and text(unit_key) != unit_key else ""
    caption_text = text("chart.bar_title" if kind == "bar" else "chart.pie_title")
    if unit:
        caption_text = f"{caption_text} ({unit})"
    set_rtl_label(caption, caption_text, top=True)
    layout.addWidget(caption)

    width, height = chart_size(series, kind)
    ratio = max(1.0, dialog.devicePixelRatioF())
    image = render_chart(
        series, kind, width=width, height=height, pixel_ratio=ratio
    )
    pixmap = QPixmap.fromImage(image)

    preview = QLabel()
    preview.setObjectName("geoAssistantChartPreview")
    preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
    preview.setPixmap(pixmap)
    preview.setMinimumSize(480, 300)

    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QScrollArea.Shape.NoFrame)
    scroll.setWidget(preview)
    layout.addWidget(scroll, 1)

    note = QLabel()
    note.setWordWrap(True)
    layout.addWidget(note)

    buttons = QHBoxLayout()
    save_button = QPushButton(text("chart.save_png"))
    save_button.setAutoDefault(False)
    save_button.setCursor(Qt.CursorShape.PointingHandCursor)
    style_button(save_button, "save")
    save_button.setToolTip(rtl_tooltip(text("tip.chart.save_png")))

    status_key = {"value": ""}

    def save_png() -> None:
        suggested = f"geo_assistant_chart_{kind}.png"
        path_str, _selected = QFileDialog.getSaveFileName(
            dialog,
            text("chart.save_dialog_title"),
            suggested,
            "PNG (*.png)",
        )
        if not path_str:
            status_key["value"] = "export.canceled"
            set_rtl_label(note, text("export.canceled"), top=True)
            return
        path = Path(path_str)
        if path.suffix.lower() != ".png":
            path = path.with_suffix(".png")
        # Re-render at export DPI for a crisp file.
        export_w, export_h = chart_size(series, kind)
        export_image = render_chart(
            series,
            kind,
            width=max(960, export_w),
            height=max(560, export_h),
            pixel_ratio=2.0,
        )
        if not export_image.save(str(path), "PNG"):
            status_key["value"] = "export.write_failed"
            set_rtl_label(note, text("export.write_failed"), top=True)
            return
        status_key["value"] = "chart.saved"
        set_rtl_label(note, text("chart.saved"), top=True)

    save_button.clicked.connect(save_png)
    buttons.addWidget(save_button)
    buttons.addStretch(1)
    close_button = QPushButton(text("dialog.result.close"))
    close_button.setAutoDefault(True)
    close_button.setDefault(True)
    close_button.clicked.connect(dialog.accept)
    buttons.addWidget(close_button)
    layout.addLayout(buttons)
    dialog.exec()
    return status_key["value"]
