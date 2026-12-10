"""Two compact language buttons with correctly painted flags."""

from qgis.PyQt.QtCore import QSize, Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from qgis.PyQt.QtWidgets import QButtonGroup, QHBoxLayout, QPushButton, QWidget

from ..core.i18n import get_language, text
from .bidi import rtl_tooltip
from .typeface import font_css

# Compact flag art; stay sharp on HiDPI via devicePixelRatio.
_FLAG_W = 14
_FLAG_H = 9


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
            button.setIcon(_flag_icon(code, button.devicePixelRatioF()))
            button.setIconSize(QSize(_FLAG_W, _FLAG_H))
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
        for code, button in self._buttons.items():
            button.setIcon(_flag_icon(code, button.devicePixelRatioF()))
            button.setIconSize(QSize(_FLAG_W, _FLAG_H))
            button.setStyleSheet(
                "QPushButton {"
                f" padding: 1px 6px; border-radius: 6px; {font_css()}"
                "}"
                "QPushButton:checked { font-weight: 700; }"
            )

    def _choose(self, code: str) -> None:
        if code != get_language():
            self.changed.emit(code)


def _flag_icon(code: str, ratio: float = 1.0) -> QIcon:
    scale = max(1, int(round(ratio))) if ratio else 1
    width = _FLAG_W * scale
    height = _FLAG_H * scale
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.GlobalColor.transparent)
    pixmap.setDevicePixelRatio(float(scale))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
    if code == "fa":
        _paint_iran(painter, width, height)
    else:
        _paint_uk(painter, width, height)
    painter.end()
    return QIcon(pixmap)


def _paint_iran(painter: QPainter, width: int, height: int) -> None:
    """Iran: green / white / red horizontal bands (1:1:1)."""
    band = max(1, height // 3)
    painter.fillRect(0, 0, width, band, QColor("#239F40"))
    painter.fillRect(0, band, width, height - 2 * band, QColor("#FFFFFF"))
    painter.fillRect(0, height - band, width, band, QColor("#DA0000"))


def _paint_uk(painter: QPainter, width: int, height: int) -> None:
    """United Kingdom: blue field, white saltire/cross, red saltire/cross."""
    blue = QColor("#012169")
    white = QColor("#FFFFFF")
    red = QColor("#C8102E")
    painter.fillRect(0, 0, width, height, blue)

    # St Andrew's white saltire (diagonal).
    white_diag = max(2, round(height * 0.28))
    _draw_saltire(painter, width, height, white, white_diag)
    # St Patrick's red saltire on the white (thinner).
    red_diag = max(1, round(height * 0.12))
    _draw_saltire(painter, width, height, red, red_diag)

    # St George's white fimbriation, then red cross.
    white_cross = max(3, round(min(width, height) * 0.36))
    red_cross = max(1, round(min(width, height) * 0.18))
    cx = width // 2
    cy = height // 2
    painter.fillRect(0, cy - white_cross // 2, width, white_cross, white)
    painter.fillRect(cx - white_cross // 2, 0, white_cross, height, white)
    painter.fillRect(0, cy - red_cross // 2, width, red_cross, red)
    painter.fillRect(cx - red_cross // 2, 0, red_cross, height, red)


def _draw_saltire(
    painter: QPainter, width: int, height: int, color: QColor, thickness: int
) -> None:
    pen = QPen(color)
    pen.setWidth(max(1, thickness))
    pen.setCapStyle(Qt.PenCapStyle.FlatCap)
    painter.setPen(pen)
    painter.drawLine(0, 0, width - 1, height - 1)
    painter.drawLine(0, height - 1, width - 1, 0)
