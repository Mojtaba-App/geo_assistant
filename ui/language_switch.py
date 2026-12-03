"""Two language buttons with a small painted flag and a text label."""

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QIcon, QPainter, QPixmap
from qgis.PyQt.QtWidgets import QButtonGroup, QHBoxLayout, QPushButton, QWidget

from ..core.i18n import get_language, text
from .bidi import rtl_tooltip
from .typeface import font_css


class LanguageSwitch(QWidget):
    """Choose Persian or English. The checked button is the active language."""

    changed = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("geoAssistantLanguage")
        self._buttons: dict[str, QPushButton] = {}
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        for code in ("fa", "en"):
            button = QPushButton(text(f"language.{code}"))
            button.setObjectName(f"language_{code}")
            button.setCheckable(True)
            button.setAutoDefault(False)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setIcon(_flag_icon(code))
            button.clicked.connect(
                lambda _checked=False, chosen=code: self._choose(chosen)
            )
            self._group.addButton(button)
            self._buttons[code] = button
            row.addWidget(button)
        self._buttons[get_language()].setChecked(True)
        self.retranslate()

    def retranslate(self) -> None:
        """Refresh labels and which button is checked."""
        self._buttons["fa"].setText("فا")
        self._buttons["en"].setText("EN")
        self._buttons["fa"].setToolTip(rtl_tooltip(text("language.fa")))
        self._buttons["en"].setToolTip(rtl_tooltip(text("language.en")))
        self._buttons[get_language()].setChecked(True)
        for button in self._buttons.values():
            button.setStyleSheet(
                f"QPushButton {{ padding: 2px 8px; border-radius: 8px; {font_css()} }}"
                "QPushButton:checked { font-weight: 700; }"
            )

    def _choose(self, code: str) -> None:
        if code != get_language():
            self.changed.emit(code)


def _flag_icon(code: str) -> QIcon:
    pixmap = QPixmap(18, 12)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
    if code == "fa":
        painter.fillRect(0, 0, 18, 4, QColor("#239f40"))
        painter.fillRect(0, 4, 18, 4, QColor("#ffffff"))
        painter.fillRect(0, 8, 18, 4, QColor("#da0000"))
    else:
        painter.fillRect(0, 0, 18, 12, QColor("#012169"))
        pen = painter.pen()
        pen.setColor(QColor("#ffffff"))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(0, 0, 18, 12)
        painter.drawLine(18, 0, 0, 12)
        painter.drawLine(0, 6, 18, 6)
        painter.drawLine(9, 0, 9, 12)
    painter.end()
    icon = QIcon(pixmap)
    return icon
