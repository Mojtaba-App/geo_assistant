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
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QShortcut,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .core.chat_client import CODE_SYSTEM, EXPRESSION_SYSTEM, ChatClient
from .core.code_scan import scan_code
from .core.profiles import PROFILE_CODE, PROFILE_EXPRESSION, unlock_secrets_if_needed
from .core.reply_text import expression_from_reply, split_fenced
from .core.runner import apply_subset, layer_context, run_console_code
from .ui.bidi import (
    align_persian,
    apply_message_color,
    apply_widget_direction,
    bind_direction,
    message_label_qss,
    rtl_tooltip,
    set_rtl_label,
)
from .ui.busy_bar import BusyBar
from .ui.buttons import restyle_buttons, style_button
from .ui.connection_box import ConnectionBox
from .ui.prompt_edit import PromptEdit


class AssistantTab(QWidget):
    """درخواست، خروجی، و اتصال مدل مخصوص همین تب."""

    def __init__(
        self,
        profile_id: str,
        connection_title: str,
        hint: str,
        action_text: str,
        action_role: str,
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
            set_rtl_label(layer_label, "لایه:")
            layout.addWidget(layer_label)
            self.layer_combo = QgsMapLayerComboBox()
            self.layer_combo.setFilters(Qgis.LayerFilter.VectorLayer)
            self.layer_combo.currentTextChanged.connect(self._sync_layer_direction)
            self._sync_layer_direction(self.layer_combo.currentText())
            layout.addWidget(self.layer_combo)

        self.prompt = PromptEdit(hint)
        self.prompt.setMinimumHeight(64)
        bind_direction(self.prompt, "rtl", top=True, rtl_if_present=True)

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
        self.action_role = action_role
        actions = QGridLayout()
        styled = (
            (self.generate_button, "generate"),
            (self.action_button, action_role),
            (self.copy_button, "copy"),
            (self.clear_button, "clear"),
        )
        for index, (button, role) in enumerate(styled):
            button.setAutoDefault(False)
            button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            style_button(button, role)
            actions.addWidget(button, index // 2, index % 2)
        layout.addLayout(actions)

        self.copy_button.setToolTip(rtl_tooltip("متن خروجی را در حافظه کپی می‌کند"))
        self.clear_button.setToolTip(
            rtl_tooltip("درخواست و خروجی همین تب را پاک می‌کند")
        )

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
        self._generating = False
        self._busy_tab: AssistantTab | None = None
        self._progress_label = ""

        body = QWidget()
        body.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(6, 6, 6, 6)

        self.heading = QLabel("دستیار هوشمند مکانی")
        self.heading.setObjectName("geoAssistantHeading")
        heading_font = self.heading.font()
        heading_font.setBold(True)
        self.heading.setFont(heading_font)
        set_rtl_label(self.heading, "دستیار هوشمند مکانی")
        layout.addWidget(self.heading)

        self.code_tab = AssistantTab(
            PROFILE_CODE,
            "اتصال مدل کد",
            "درخواست خود را بنویسید… مثلاً: مساحت هر عارضه را محاسبه کن",
            "اجرا",
            "run",
        )
        self.expression_tab = AssistantTab(
            PROFILE_EXPRESSION,
            "اتصال مدل عبارت",
            "شرط یا محاسبه را بنویسید… مثلاً: عوارض با جمعیت بیش از ۱۰۰۰",
            "اعمال فیلتر",
            "filter",
            with_layer=True,
        )

        self.tabs = QTabWidget()
        self.tabs.addTab(self.code_tab, "کد")
        self.tabs.addTab(self.expression_tab, "عبارت")
        self.tabs.setTabToolTip(0, rtl_tooltip("تولید کد PyQGIS با مدل همین تب"))
        self.tabs.setTabToolTip(1, rtl_tooltip("تولید عبارت QGIS با مدل همین تب"))
        layout.addWidget(self.tabs, 1)

        self.progress = BusyBar()
        layout.addWidget(self.progress)

        self.status = QLabel("آماده")
        self.status.setWordWrap(True)
        self.set_status("آماده")
        layout.addWidget(self.status)

        for tab in (self.code_tab, self.expression_tab):
            tab.connection.reported.connect(self.set_status)
            tab.generate_button.clicked.connect(self.generate)
            tab.action_button.clicked.connect(self.run_action)
            tab.copy_button.clicked.connect(self.copy_output)
            tab.clear_button.clicked.connect(self.clear_current)
            tab.generate_button.setToolTip(
                rtl_tooltip(
                    "درخواست را با مدل همین تب به کد یا عبارت تبدیل می‌کند. میانبر Ctrl+Enter"
                )
            )
            action_tip = (
                "کد خروجی را پس از تأیید شما اجرا می‌کند. این بررسی جعبهٔ امن نیست."
                if tab is self.code_tab
                else "عبارت خروجی را پس از بررسی، فیلتر لایه می‌کند. متن خالی فیلتر را برمی‌دارد."
            )
            tab.action_button.setToolTip(rtl_tooltip(action_tip))

        self._chat = ChatClient(self)
        self._chat.finished.connect(self._on_chat_finished)
        self._chat.progressed.connect(self._on_chat_progress)

        cancel = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        cancel.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        cancel.activated.connect(self.abort_work)
        for sequence in (
            QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_Return),
            QKeySequence(Qt.Modifier.CTRL | Qt.Key.Key_Enter),
        ):
            shortcut = QShortcut(sequence, self)
            shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            shortcut.activated.connect(self.generate)

        self.setWidget(body)

    def set_status(self, text: str) -> None:
        set_rtl_label(self.status, text, top=True)
        apply_message_color(self.status)
        align_persian(self.status, top=True)

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            apply_message_color(self.status)
            restyle_buttons(self)

    def generate(self) -> None:
        """Ask the current tab's model to write code or an expression."""
        if self._generating:
            self._cancel_generate()
            return
        tab = self._current_tab()
        prompt = tab.prompt.toPlainText().strip()
        if not prompt:
            self.set_status("متن درخواست را بنویسید.")
            return
        base_url = tab.connection.base_url.text().strip()
        model = tab.connection.model.currentText().strip()
        if not base_url or not model:
            self.set_status("نشانی و نام مدل همین تب را وارد کنید.")
            return
        system = CODE_SYSTEM if tab is self.code_tab else EXPRESSION_SYSTEM
        if tab.layer_combo is not None:
            prompt += layer_context(tab.layer_combo.currentLayer())
        self._generating = True
        self._busy_tab = tab
        self._set_generate_busy(True)
        self.set_status("در حال تولید…")
        self._chat.start(
            base_url,
            tab.connection.api_key.text().strip(),
            model,
            prompt,
            system,
        )

    def run_action(self) -> None:
        """Run reviewed code, or apply the expression as a layer filter."""
        tab = self._current_tab()
        text = tab.output.toPlainText().strip()
        if tab is self.code_tab:
            self._run_code(text)
            return
        layer = tab.layer_combo.currentLayer() if tab.layer_combo is not None else None
        ok, message = apply_subset(layer, text)
        self.set_status(message)
        if not ok:
            return

    def copy_output(self) -> None:
        text = self._current_tab().output.toPlainText()
        if not text.strip():
            self.set_status("چیزی برای کپی نیست.")
            return
        QApplication.clipboard().setText(text)
        self.set_status("خروجی در حافظه کپی شد.")

    def clear_current(self) -> None:
        tab = self._current_tab()
        tab.prompt.clear()
        tab.output.clear()
        self.set_status("درخواست و خروجی پاک شد.")

    def abort_work(self) -> None:
        self.code_tab.abort_connection_test()
        self.expression_tab.abort_connection_test()
        if self._generating:
            self._cancel_generate()

    def closeEvent(self, event) -> None:
        self.abort_work()
        self.closingPlugin.emit()
        event.accept()

    def _on_chat_finished(self, ok: bool, message: str, content: str) -> None:
        tab = self._busy_tab
        self._generating = False
        self._set_generate_busy(False)
        if not ok or tab is None:
            self.set_status(message)
            return
        if tab is self.code_tab:
            code, explanation = split_fenced(content)
            tab.output.setPlainText(code)
            self.set_status(
                explanation or "کد در خروجی قرار گرفت. پیش از اجرا آن را بخوانید."
            )
            return
        expression, explanation = expression_from_reply(content)
        tab.output.setPlainText(expression)
        self.set_status(explanation or "عبارت در خروجی قرار گرفت.")

    def _run_code(self, source: str) -> None:
        if not source:
            self.set_status("اول کد را تولید کنید یا در خروجی بنویسید.")
            return
        warnings = scan_code(source)
        if warnings and warnings[0].startswith("خطای نحوی"):
            self.set_status(warnings[0])
            return
        if not self._confirm_run(warnings):
            self.set_status("اجرا لغو شد.")
            return
        ok, report = run_console_code(source)
        self._show_report(ok, report)

    def _confirm_run(self, warnings: list[str]) -> bool:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning if warnings else QMessageBox.Icon.Question)
        box.setWindowTitle("اجرای کد")
        box.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setStyleSheet(message_label_qss(box))
        lines = [
            "کد روی همین پروژه و در نخ اصلی QGIS اجرا می‌شود.",
            "این بررسی جعبهٔ امن نیست. بهتر است روی یک کپی از داده کار کنید.",
        ]
        if warnings:
            lines.append("")
            lines.extend(warnings)
        box.setText("\n".join(lines))
        accept = box.addButton("اجرا", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("انصراف", QMessageBox.ButtonRole.RejectRole)
        box.exec()
        return box.clickedButton() is accept

    def _show_report(self, ok: bool, report: str) -> None:
        summary = "کد اجرا شد." if ok else "اجرای کد خطا داد."
        self.set_status(summary if len(report) > 180 else report)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information if ok else QMessageBox.Icon.Critical)
        box.setWindowTitle("نتیجهٔ اجرا")
        box.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        box.setText(summary)
        box.setDetailedText(report)
        box.setStyleSheet(message_label_qss(box))
        box.exec()

    def _cancel_generate(self) -> None:
        self._chat.abort()
        self._generating = False
        self._set_generate_busy(False)
        self.set_status("تولید لغو شد.")

    def _on_chat_progress(self, ratio: float, label: str) -> None:
        self.progress.set_ratio(ratio)
        if label and label != self._progress_label:
            self._progress_label = label
            self.set_status(label)

    def _set_generate_busy(self, busy: bool) -> None:
        for tab in (self.code_tab, self.expression_tab):
            tab.generate_button.setText("لغو" if busy else "تولید")
            style_button(tab.generate_button, "cancel" if busy else "generate")
            tab.action_button.setEnabled(not busy)
            tab.generate_button.setEnabled(True)
        if busy:
            self._progress_label = "در حال تولید…"
            self.progress.start()
        else:
            self.progress.stop()

    def _current_tab(self) -> AssistantTab:
        widget = self.tabs.currentWidget()
        if isinstance(widget, AssistantTab):
            return widget
        return self.code_tab
