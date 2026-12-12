"""Compact export buttons for TXT / HTML / CSV / XLSX / PDF."""

from __future__ import annotations

from pathlib import Path

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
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
    """Row of format buttons. Emits status catalog keys after each attempt."""

    reported = pyqtSignal(str, str)  # key, tone

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._payload = ""
        self._buttons: dict[str, QPushButton] = {}
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        for fmt in export_formats():
            button = QPushButton(text(f"export.{fmt}"))
            button.setObjectName(f"export_{fmt}")
            button.setAutoDefault(False)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
            style_button(button, "copy")
            button.clicked.connect(lambda _checked=False, kind=fmt: self._export(kind))
            self._buttons[fmt] = button
            row.addWidget(button)
        row.addStretch(1)
        self.set_payload("")
        self.retranslate()

    def set_payload(self, payload: str) -> None:
        """Enable buttons only when there is content to export."""
        self._payload = payload or ""
        enabled = bool(self._payload.strip())
        for button in self._buttons.values():
            button.setEnabled(enabled)

    def set_locked(self, locked: bool) -> None:
        """Disable exports while a session operation is running."""
        if locked:
            for button in self._buttons.values():
                button.setEnabled(False)
            return
        self.set_payload(self._payload)

    def retranslate(self) -> None:
        for fmt, button in self._buttons.items():
            button.setText(text(f"export.{fmt}"))
            button.setToolTip(rtl_tooltip(text(f"tip.export.{fmt}")))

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
