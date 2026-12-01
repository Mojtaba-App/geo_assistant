"""رابط پنل دستیار. هر تب اتصال مدل خودش را دارد."""

from qgis.core import Qgis
from qgis.gui import QgsMapLayerComboBox
from qgis.PyQt.QtCore import QEvent, Qt, pyqtSignal
from qgis.PyQt.QtGui import QFontDatabase, QKeySequence
from qgis.PyQt.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDockWidget,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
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

from .core.chat_client import (
    CODE_SYSTEM,
    EXPRESSION_SYSTEM,
    PROCESSING_SYSTEM,
    ChatClient,
)
from .core.code_scan import scan_code
from .core.followup import followup_note
from .core.notices import persian_digits
from .core.processing_catalog import (
    accept_installed,
    algorithm_catalog,
    algorithm_label,
    open_algorithm_dialog,
)
from .core.processing_plan import processing_steps, render_plan
from .core.profiles import (
    PROFILE_CODE,
    PROFILE_EXPRESSION,
    PROFILE_PROCESSING,
    unlock_secrets_if_needed,
)
from .core.reply_text import expression_from_reply, split_fenced
from .core.runner import (
    apply_subset,
    map_context,
    restore_previous_subset,
    run_console_code,
)
from .ui.bidi import (
    align_persian,
    apply_status_color,
    apply_widget_direction,
    bind_direction,
    force_ltr,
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
        mono_output: bool = True,
        examples: tuple[tuple[str, str], ...] = (),
        undo_filter: bool = False,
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
        self.sample_buttons: list[tuple[QPushButton, str]] = []
        if examples:
            samples = QHBoxLayout()
            for label, text in examples:
                button = QPushButton(label)
                button.setAutoDefault(False)
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                button.setToolTip(rtl_tooltip(text))
                samples.addWidget(button)
                self.sample_buttons.append((button, text))
            samples.addStretch(1)
            layout.addLayout(samples)

        self.output = QPlainTextEdit()
        self.output.setMinimumHeight(64)
        self.algorithm_ids: list[str] = []
        if mono_output:
            self.output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            self.output.setFont(
                QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
            )
            bind_direction(self.output, "ltr", top=True)
        else:
            self.output.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
            bind_direction(self.output, "rtl", top=True, rtl_if_present=True)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self.prompt)
        splitter.addWidget(self.output)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        splitter.setChildrenCollapsible(False)
        layout.addWidget(splitter, 1)

        self.generate_button = QPushButton("تولید")
        self.action_button = QPushButton(action_text)
        self.undo_button: QPushButton | None = None
        if undo_filter:
            self.undo_button = QPushButton("برگشت فیلتر")
        self.copy_button = QPushButton("کپی")
        self.clear_button = QPushButton("پاک کردن")
        self.action_role = action_role
        actions = QGridLayout()
        styled: list[tuple[QPushButton, str]] = [
            (self.generate_button, "generate"),
            (self.action_button, action_role),
        ]
        if self.undo_button is not None:
            styled.append((self.undo_button, "filter"))
        styled.extend(((self.copy_button, "copy"), (self.clear_button, "clear")))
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
        self._sent_prompt: dict[str, str] = {}
        self._failure: dict[str, str] = {}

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
            examples=(
                ("مساحت", "مساحت هر عارضه را محاسبه کن و چاپ کن"),
                ("کپی لایه", "لایه فعال را در یک لایه حافظه موقت کپی کن"),
            ),
        )
        self.expression_tab = AssistantTab(
            PROFILE_EXPRESSION,
            "اتصال مدل عبارت",
            "شرط یا محاسبه را بنویسید… مثلاً: عوارض با جمعیت بیش از ۱۰۰۰",
            "اعمال فیلتر",
            "filter",
            with_layer=True,
            examples=(
                ("جمعیت", "عوارض با جمعیت بیش از ۱۰۰۰"),
                ("هکتار", "مساحت را به هکتار نشان بده"),
            ),
            undo_filter=True,
        )
        self.processing_tab = AssistantTab(
            PROFILE_PROCESSING,
            "اتصال مدل پردازش",
            "تحلیل را بنویسید… مثلاً: نقاط داخل محدوده و فاصله تا نزدیک‌ترین راه",
            "باز کردن ابزار",
            "toolbox",
            with_layer=True,
            mono_output=False,
            examples=(
                ("حریم", "دور عوارض یک حریم بساز"),
                ("فاصله", "نقاط داخل محدوده و فاصله تا نزدیک‌ترین راه"),
            ),
        )

        self.tabs = QTabWidget()
        self.tabs.addTab(self.code_tab, "کد")
        self.tabs.addTab(self.expression_tab, "عبارت")
        self.tabs.addTab(self.processing_tab, "پردازش")
        self.tabs.setTabToolTip(0, rtl_tooltip("تولید کد PyQGIS با مدل همین تب"))
        self.tabs.setTabToolTip(1, rtl_tooltip("تولید عبارت QGIS با مدل همین تب"))
        self.tabs.setTabToolTip(
            2, rtl_tooltip("پیشنهاد ابزار Processing و ترتیب مراحل با مدل همین تب")
        )
        layout.addWidget(self.tabs, 1)

        self.progress = BusyBar()
        self.progress.elapsedSeconds.connect(self._on_elapsed)
        layout.addWidget(self.progress)

        self._status_plain = ""
        self._status_tone = "plain"
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.status.setCursor(Qt.CursorShape.IBeamCursor)
        self.status.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.status.customContextMenuRequested.connect(self._status_menu)
        self.status.installEventFilter(self)
        self.set_status("آماده", "plain")
        layout.addWidget(self.status)

        tips = {
            self.code_tab: "کد خروجی را پس از تأیید شما اجرا می‌کند. این بررسی جعبهٔ امن نیست.",
            self.expression_tab: "عبارت خروجی را پس از بررسی، فیلتر لایه می‌کند. متن خالی فیلتر را برمی‌دارد.",
            self.processing_tab: "پنجرهٔ رسمی همان ابزار را باز می‌کند. الگوریتم اینجا اجرا نمی‌شود.",
        }
        for tab in self._all_tabs():
            tab.connection.reported.connect(self.set_status)
            tab.generate_button.clicked.connect(self.generate)
            tab.action_button.clicked.connect(self.run_action)
            tab.copy_button.clicked.connect(self.copy_output)
            tab.clear_button.clicked.connect(self.clear_current)
            tab.generate_button.setToolTip(
                rtl_tooltip("درخواست را با مدل همین تب می‌فرستد. میانبر Ctrl+Enter")
            )
            tab.action_button.setToolTip(rtl_tooltip(tips[tab]))
            for button, text in tab.sample_buttons:
                button.clicked.connect(
                    lambda _checked=False, current=tab, sample=text: self._use_sample(
                        current, sample
                    )
                )
            if tab.undo_button is not None:
                tab.undo_button.setToolTip(
                    rtl_tooltip(
                        "آخرین فیلتری که همین افزونه روی این لایه گذاشت برمی‌گردد"
                    )
                )
                tab.undo_button.clicked.connect(self.undo_filter)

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

    def set_status(self, text: str, tone: str = "alert") -> None:
        self._status_plain = text
        self._status_tone = tone
        self._paint_status()

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            self._paint_status()
            restyle_buttons(self)

    def eventFilter(self, watched, event) -> bool:
        if (
            watched is self.status
            and event.type() == QEvent.Type.KeyPress
            and event.matches(QKeySequence.StandardKey.Copy)
        ):
            self._copy_status()
            return True
        return super().eventFilter(watched, event)

    def _paint_status(self) -> None:
        color = apply_status_color(self.status, self._status_tone)
        set_rtl_label(self.status, self._status_plain, top=True, color=color)
        self.status.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        align_persian(self.status, top=True)

    def _status_menu(self, pos) -> None:
        menu = QMenu(self.status)
        menu.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        menu.addAction("کپی متن", self._copy_status)
        menu.exec(self.status.mapToGlobal(pos))

    def _copy_status(self) -> None:
        selected = self.status.selectedText().strip()
        QApplication.clipboard().setText(selected or self._status_plain)

    def generate(self) -> None:
        """Ask the current tab's model to write code or an expression."""
        if self._generating:
            self._cancel_generate()
            return
        tab = self._current_tab()
        user_prompt = tab.prompt.toPlainText().strip()
        if not user_prompt:
            self.set_status("متن درخواست را بنویسید.")
            return
        base_url = tab.connection.base_url.text().strip()
        model = tab.connection.model.currentText().strip()
        if not base_url or not model:
            self.set_status("نشانی و نام مدل همین تب را وارد کنید.")
            return
        systems = {
            self.code_tab: CODE_SYSTEM,
            self.expression_tab: EXPRESSION_SYSTEM,
            self.processing_tab: PROCESSING_SYSTEM,
        }
        profile_id = tab.connection.profile_id
        note = followup_note(
            user_prompt,
            self._sent_prompt.get(profile_id, ""),
            self._failure.get(profile_id, ""),
        )
        prompt = user_prompt + note
        layer = tab.layer_combo.currentLayer() if tab.layer_combo is not None else None
        context = map_context(layer, include_active=tab is self.code_tab)
        if context:
            prompt += "\n\n" + context
        if tab is self.processing_tab:
            catalog = algorithm_catalog(user_prompt)
            if not catalog:
                self.set_status("Processing در این QGIS در دسترس نیست.")
                return
            prompt += "\n\nInstalled algorithms that match the request (id | name):\n"
            prompt += catalog
        self._sent_prompt[profile_id] = user_prompt
        self._generating = True
        self._busy_tab = tab
        self._progress_label = "در حال اصلاح با خطای قبلی…" if note else "در حال تولید…"
        self._set_generate_busy(True)
        self.set_status(self._progress_label, "plain")
        self._chat.start(
            base_url,
            tab.connection.api_key.text().strip(),
            model,
            prompt,
            systems[tab],
        )

    def run_action(self) -> None:
        """Run reviewed code, or apply the expression as a layer filter."""
        tab = self._current_tab()
        text = tab.output.toPlainText().strip()
        if tab is self.code_tab:
            self._run_code(text)
            return
        if tab is self.processing_tab:
            self._open_processing(tab, text)
            return
        layer = tab.layer_combo.currentLayer() if tab.layer_combo is not None else None
        ok, message = apply_subset(layer, text)
        if ok:
            self._clear_failure(tab)
        else:
            self._remember_failure(tab, message)
        self.set_status(message, "ok" if ok else "alert")

    def undo_filter(self) -> None:
        """Restore the subset saved before the latest filter on the chosen layer."""
        tab = self.expression_tab
        layer = tab.layer_combo.currentLayer() if tab.layer_combo is not None else None
        ok, message = restore_previous_subset(layer)
        self.set_status(message, "ok" if ok else "alert")

    def _use_sample(self, tab: AssistantTab, text: str) -> None:
        if tab.prompt.toPlainText().strip():
            self.set_status(
                "کادر درخواست پر است. برای نمونه، اول آن را پاک کنید.", "plain"
            )
            return
        tab.prompt.setPlainText(text)

    def _remember_failure(self, tab: AssistantTab, failure: str) -> None:
        self._failure[tab.connection.profile_id] = failure

    def _clear_failure(self, tab: AssistantTab) -> None:
        self._failure.pop(tab.connection.profile_id, None)

    def copy_output(self) -> None:
        text = self._current_tab().output.toPlainText()
        if not text.strip():
            self.set_status("چیزی برای کپی نیست.")
            return
        QApplication.clipboard().setText(text)
        self.set_status("خروجی در حافظه کپی شد.", "plain")

    def clear_current(self) -> None:
        tab = self._current_tab()
        tab.prompt.clear()
        tab.output.clear()
        tab.algorithm_ids = []
        self.set_status("درخواست و خروجی پاک شد.", "plain")

    def abort_work(self) -> None:
        for tab in self._all_tabs():
            tab.abort_connection_test()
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
            if tab is not None and "لغو" not in message:
                self._remember_failure(tab, message)
            self.set_status(message)
            return
        self._clear_failure(tab)
        if tab is self.code_tab:
            code, explanation = split_fenced(content)
            tab.output.setPlainText(code)
            self.set_status(
                explanation or "کد در خروجی قرار گرفت. پیش از اجرا آن را بخوانید.",
                "guide",
            )
            return
        if tab is self.processing_tab:
            self._show_processing_plan(tab, content)
            return
        expression, explanation = expression_from_reply(content)
        tab.output.setPlainText(expression)
        self.set_status(explanation or "عبارت در خروجی قرار گرفت.", "guide")

    def _run_code(self, source: str) -> None:
        if not source:
            self.set_status("اول کد را تولید کنید یا در خروجی بنویسید.")
            return
        warnings = scan_code(source)
        if warnings and warnings[0].startswith("خطای نحوی"):
            self._remember_failure(self.code_tab, warnings[0])
            self.set_status(warnings[0])
            return
        if not self._confirm_run(warnings):
            self.set_status("اجرا لغو شد.")
            return
        ok, report = run_console_code(source)
        if ok:
            self._clear_failure(self.code_tab)
        else:
            self._remember_failure(self.code_tab, report)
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
        self.set_status(
            summary if len(report) > 180 else report, "guide" if ok else "alert"
        )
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
        self.set_status("تولید لغو شد.", "plain")

    def _on_chat_progress(self, ratio: float, label: str) -> None:
        self.progress.set_ratio(ratio)
        if label and label != self._progress_label:
            self._progress_label = label
            self._show_busy(label)

    def _on_elapsed(self, _seconds: int) -> None:
        if self._generating and self._progress_label:
            self._show_busy(self._progress_label)

    def _show_busy(self, label: str) -> None:
        seconds = self.progress.elapsed()
        if seconds > 0:
            label = f"{label} ({persian_digits(seconds)} ثانیه)"
        self.set_status(label, "plain")

    def _show_processing_plan(self, tab: AssistantTab, content: str) -> None:
        steps, overview = processing_steps(content)
        accepted, rejected = accept_installed(steps)
        tab.algorithm_ids = [algorithm_id for algorithm_id, _reason in accepted]
        names = {
            algorithm_id: algorithm_label(algorithm_id)
            for algorithm_id in tab.algorithm_ids
        }
        tab.output.setPlainText(render_plan(accepted, names))
        if not accepted:
            self._remember_failure(tab, "ابزار معتبری در پاسخ مدل نبود.")
            self.set_status("ابزار معتبری در پاسخ مدل نبود. درخواست را دقیق‌تر بنویسید.")
            return
        note = (
            overview
            or "ترتیب ابزارها آماده است. باز کردن ابزار، الگوریتم را اجرا نمی‌کند."
        )
        if rejected:
            note += " این شناسه‌ها در جعبه‌ابزار نیست: " + "، ".join(rejected[:8])
        self.set_status(note, "guide")

    def _open_processing(self, tab: AssistantTab, text: str) -> None:
        algorithm_ids = list(tab.algorithm_ids)
        if not algorithm_ids:
            parsed, _overview = processing_steps(text)
            accepted, _rejected = accept_installed(parsed)
            algorithm_ids = [algorithm_id for algorithm_id, _reason in accepted]
            tab.algorithm_ids = algorithm_ids
        if not algorithm_ids:
            self.set_status("ابزار معتبری در خروجی نیست.")
            return
        chosen = self._choose_algorithm(algorithm_ids)
        if not chosen:
            self.set_status("باز کردن ابزار لغو شد.", "plain")
            return
        ok, message = open_algorithm_dialog(chosen)
        self.set_status(message, "guide" if ok else "alert")

    def _choose_algorithm(self, algorithm_ids: list[str]) -> str:
        if len(algorithm_ids) == 1:
            return algorithm_ids[0]
        dialog = QDialog(self)
        dialog.setWindowTitle("باز کردن ابزار")
        dialog.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        layout = QVBoxLayout(dialog)
        label = QLabel()
        set_rtl_label(
            label,
            "یکی از مراحل را انتخاب کنید. ابزار تا تأیید شما در پنجرهٔ رسمی اجرا نمی‌شود.",
            top=True,
        )
        label.setWordWrap(True)
        combo = QComboBox()
        for algorithm_id in algorithm_ids:
            title = algorithm_label(algorithm_id) or algorithm_id
            combo.addItem(f"{title} — {algorithm_id}", algorithm_id)
        force_ltr(combo)
        open_button = QPushButton("باز کردن")
        cancel_button = QPushButton("انصراف")
        open_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)
        layout.addWidget(label)
        layout.addWidget(combo)
        layout.addWidget(open_button)
        layout.addWidget(cancel_button)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return ""
        chosen = combo.currentData()
        return chosen if isinstance(chosen, str) else ""

    def _all_tabs(self) -> tuple[AssistantTab, AssistantTab, AssistantTab]:
        return (self.code_tab, self.expression_tab, self.processing_tab)

    def _set_generate_busy(self, busy: bool) -> None:
        for tab in self._all_tabs():
            tab.generate_button.setText("لغو" if busy else "تولید")
            style_button(tab.generate_button, "cancel" if busy else "generate")
            tab.action_button.setEnabled(not busy)
            tab.generate_button.setEnabled(True)
        if busy:
            self.progress.start()
        else:
            self.progress.stop()

    def _current_tab(self) -> AssistantTab:
        widget = self.tabs.currentWidget()
        if isinstance(widget, AssistantTab):
            return widget
        return self.code_tab
