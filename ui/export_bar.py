"""Compact Copy + TXT / HTML / CSV / XLSX / PDF actions for the run result dialog."""

from __future__ import annotations

from pathlib import Path

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (
    QApplication,
    QFileDialog,
    QGridLayout,
    QPushButton,
    QSizePolicy,
    QWidget,
)

from ..core.export_output import export_formats, export_output
from ..core.i18n import text
from .bidi import rtl_tooltip
from .buttons import style_button

_FILTERS = {
    "txt": "Text (*.txt)",
    "html": "HTML (*.html)",
    "csv": "CSV (*.csv)",
    "xlsx": "Excel (*.xlsx)",
    "pdf": "PDF (*.pdf)",
}


class ExportBar(QWidget):
    """Copy plus format buttons. Emits status catalog keys after each attempt."""

    reported = pyqtSignal(str, str)  # key, tone

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._payload = ""
        self._buttons: dict[str, QPushButton] = {}
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(4)
        grid.setVerticalSpacing(4)

        self.copy_button = QPushButton("Copy")
        self.copy_button.setObjectName("export_copy")
        self.copy_button.setAutoDefault(False)
        self.copy_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_button.setSizePolicy(
            QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed
        )
        style_button(self.copy_button, "copy")
        self.copy_button.clicked.connect(self._copy)
        buttons: list[QPushButton] = [self.copy_button]

        for fmt in export_formats():
            button = QPushButton(text(f"export.{fmt}"))
            button.setObjectName(f"export_{fmt}")
            button.setAutoDefault(False)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
            style_button(button, "copy")
            button.clicked.connect(lambda _checked=False, kind=fmt: self._export(kind))
            self._buttons[fmt] = button
            buttons.append(button)
        for index, button in enumerate(buttons):
            grid.addWidget(button, index // 3, index % 3)
        self.set_payload("")
        self.retranslate()

    def set_payload(self, payload: str) -> None:
        """Enable buttons only when there is content to export."""
        self._payload = payload or ""
        enabled = bool(self._payload.strip())
        self.copy_button.setEnabled(enabled)
        for button in self._buttons.values():
            button.setEnabled(enabled)

    def retranslate(self) -> None:
        self.copy_button.setText(text("export.copy"))
        self.copy_button.setToolTip(rtl_tooltip(text("tip.export.copy")))
        for fmt, button in self._buttons.items():
            button.setText(text(f"export.{fmt}"))
            button.setToolTip(rtl_tooltip(text(f"tip.export.{fmt}")))

    def _copy(self) -> None:
        if not self._payload.strip():
            self.reported.emit("status.nothing_to_copy", "alert")
            return
        QApplication.clipboard().setText(self._payload)
        self.reported.emit("dialog.result.copied", "ok")

    def _export(self, fmt: str) -> None:
        if not self._payload.strip():
            self.reported.emit("status.nothing_to_copy", "alert")
            return
        suggested = f"geo_assistant_output.{fmt}"
        path_str, _selected = QFileDialog.getSaveFileName(
            self,
            text("export.dialog_title"),
            suggested,
            _FILTERS[fmt],
        )
        if not path_str:
            self.reported.emit("export.canceled", "plain")
            return
        path = Path(path_str)
        if path.suffix.lower() != f".{fmt}":
            path = path.with_suffix(f".{fmt}")
        error = export_output(path, self._payload, fmt)
        if error:
            self.reported.emit(error, "alert")
            return
        self.reported.emit("export.saved", "ok")
