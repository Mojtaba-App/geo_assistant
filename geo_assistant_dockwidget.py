"""رابط پنل دستیار. هر تب اتصال مدل خودش را دارد."""

from qgis.core import Qgis
from qgis.gui import QgsMapLayerComboBox
from qgis.PyQt.QtCore import QEvent, Qt, pyqtSignal
from qgis.PyQt.QtGui import QFontDatabase, QKeySequence
from qgis.PyQt.QtWidgets import (
    QApplication,
    QDockWidget,
    QGridLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QShortcut,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .core.profiles import PROFILE_CODE, PROFILE_EXPRESSION, unlock_secrets_if_needed
from .ui.bidi import (
    align_persian,
    apply_message_color,
    apply_widget_direction,
    bind_direction,
    rtl_tooltip,
)
from .ui.connection_box import ConnectionBox


class AssistantTab(QWidget):
    """درخواست، خروجی، و اتصال مدل مخصوص همین تب."""

    def __init__(
        self,
        profile_id: str,
        connection_title: str,
        hint: str,
        action_text: str,
        with_layer: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        self.connection = ConnectionBox(profile_id, connection_title)
        layout.addWidget(self.connection)

        self.layer_combo: QgsMapLayerComboBox | None = None
        if with_layer:
            layer_label = QLabel("لایه:")
            align_persian(layer_label)
            layout.addWidget(layer_label)
            self.layer_combo = QgsMapLayerComboBox()
            self.layer_combo.setFilters(Qgis.LayerFilter.VectorLayer)
            self.layer_combo.currentTextChanged.connect(self._sync_layer_direction)
            self._sync_layer_direction(self.layer_combo.currentText())
            layout.addWidget(self.layer_combo)

        self.prompt = QPlainTextEdit()
        self.prompt.setPlaceholderText(hint)
        self.prompt.setMinimumHeight(64)
        bind_direction(self.prompt, "rtl", top=True)

        self.output = QPlainTextEdit()
        self.output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.output.setFont(
            QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
        )
        self.output.setMinimumHeight(64)
        bind_direction(self.output, "ltr", top=True)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self.prompt)
        splitter.addWidget(self.output)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)

        self.generate_button = QPushButton("تولید")
        self.action_button = QPushButton(action_text)
        self.copy_button = QPushButton("کپی")
        self.clear_button = QPushButton("پاک کردن")
        actions = QGridLayout()
        buttons = (
            self.generate_button,
            self.action_button,
            self.copy_button,
            self.clear_button,
        )
        for index, button in enumerate(buttons):
            button.setAutoDefault(False)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            actions.addWidget(button, index // 2, index % 2)
        layout.addLayout(actions)

        self.copy_button.clicked.connect(self.copy_output)
        self.clear_button.clicked.connect(self.clear)
        self.copy_button.setToolTip(rtl_tooltip("متن خروجی را در حافظه کپی می‌کند"))
        self.clear_button.setToolTip(
            rtl_tooltip("درخواست و خروجی همین تب را پاک می‌کند")
        )

    def copy_output(self) -> None:
        QApplication.clipboard().setText(self.output.toPlainText())

    def clear(self) -> None:
        self.prompt.clear()
        self.output.clear()

    def abort_connection_test(self) -> None:
        self.connection.abort()

    def _sync_layer_direction(self, text: str) -> None:
        if self.layer_combo is not None:
            apply_widget_direction(self.layer_combo, text, default="rtl")


class GeoAssistantDockWidget(QDockWidget):
    """پنل راست‌چین. تب کد و تب عبارت هر کدام یک مدل جدا دارند."""

    closingPlugin = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("دستیار هوشمند مکانی", parent)
        self.setObjectName("GeoAssistantDockWidget")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        unlock_secrets_if_needed()

        body = QWidget()
        body.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(6, 6, 6, 6)

        self.heading = QLabel("دستیار هوشمند مکانی")
        self.heading.setObjectName("geoAssistantHeading")
        heading_font = self.heading.font()
        heading_font.setBold(True)
        self.heading.setFont(heading_font)
        align_persian(self.heading)
        layout.addWidget(self.heading)

        self.code_tab = AssistantTab(
            PROFILE_CODE,
            "اتصال مدل کد",
            "درخواست خود را بنویسید… مثلاً: مساحت هر عارضه را محاسبه کن",
            "اجرا",
        )
        self.expression_tab = AssistantTab(
            PROFILE_EXPRESSION,
            "اتصال مدل عبارت",
            "شرط یا محاسبه را بنویسید… مثلاً: عوارض با جمعیت بیش از ۱۰۰۰",
            "اعمال فیلتر",
            with_layer=True,
        )

        self.tabs = QTabWidget()
        self.tabs.addTab(self.code_tab, "کد")
        self.tabs.addTab(self.expression_tab, "عبارت")
        self.tabs.setTabToolTip(0, rtl_tooltip("تولید کد PyQGIS با مدل همین تب"))
        self.tabs.setTabToolTip(1, rtl_tooltip("تولید عبارت QGIS با مدل همین تب"))
        layout.addWidget(self.tabs, 1)

        self.status = QLabel("آماده")
        self.status.setWordWrap(True)
        align_persian(self.status, top=True)
        apply_message_color(self.status)
        layout.addWidget(self.status)

        for tab in (self.code_tab, self.expression_tab):
            tab.connection.reported.connect(self.set_status)
            tab.generate_button.clicked.connect(self.not_ready)
            tab.action_button.clicked.connect(self.not_ready)
            tab.generate_button.setToolTip(rtl_tooltip("تولید هنوز فعال نشده است"))
            tab.action_button.setToolTip(rtl_tooltip("اجرا هنوز فعال نشده است"))

        cancel = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        cancel.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        cancel.activated.connect(self.abort_tests)

        self.setWidget(body)

    def set_status(self, text: str) -> None:
        self.status.setText(text)
        align_persian(self.status, top=True)
        apply_message_color(self.status)

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            apply_message_color(self.status)

    def not_ready(self) -> None:
        self.set_status("این بخش در گام بعد فعال می‌شود.")

    def abort_tests(self) -> None:
        self.code_tab.abort_connection_test()
        self.expression_tab.abort_connection_test()

    def closeEvent(self, event) -> None:
        self.abort_tests()
        self.closingPlugin.emit()
        event.accept()
