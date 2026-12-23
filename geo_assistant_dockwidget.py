"""رابط پنل دستیار. هر تب اتصال مدل خودش را دارد."""

from qgis.core import Qgis, QgsVectorLayer
from qgis.gui import QgsMapLayerComboBox
from qgis.PyQt.QtCore import QEvent, QRect, QSize, Qt, QTimer, pyqtSignal
from qgis.PyQt.QtGui import QGuiApplication, QKeySequence
from qgis.PyQt.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDockWidget,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QShortcut,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .core.chat_client import (
    ChatClient,
    code_system,
    expression_system,
    processing_system,
)
from .core.code_scan import scan_code
from .core.filter_expr import looks_like_field_calculator
from .core.followup import followup_note
from .core.refine import original_request, refine_block_key, refine_user_text
from .core.frame_fit import fit_frame
from .core.i18n import key_for, load_language, remember_language, text
from .core.notices import persian_digits
from .core.processing_catalog import (
    accept_installed,
    algorithm_catalog,
    algorithm_label,
    open_algorithm_dialog,
)
from .core.status_clear import STATUS_CLEAR_MS, should_auto_clear
from .core.processing_plan import processing_steps, render_plan
from .core.profiles import (
    PROFILE_CODE,
    PROFILE_EXPRESSION,
    PROFILE_PROCESSING,
    unlock_secrets_if_needed,
)
from .core.reply_text import expression_from_reply, split_fenced
from .core.runner import (
    active_vector_layer,
    apply_subset,
    map_context,
    restore_previous_subset,
    run_console_code,
)
from .core.action_history import load_history, preview_label, remember_action
from .core.session_prefs import (
    load_draft,
    load_last_tab,
    save_draft,
    save_last_tab,
)
from .ui.bidi import (
    apply_status_color,
    apply_widget_direction,
    bind_direction,
    force_ltr,
    refresh_direction,
    rtl_tooltip,
    set_message_label,
    set_rtl_label,
    ui_layout_direction,
)
from .ui.busy_bar import BusyBar
from .ui.buttons import restyle_buttons, style_button
from .ui.connection_box import ConnectionBox
from .ui.help_panel import HelpPanel
from .ui.language_switch import LanguageSwitch
from .ui.prompt_edit import PromptEdit
from .ui.refine_dialog import ask_refine_instruction
from .ui.run_dialogs import confirm_run, show_run_report
from .ui.step_bar import StepBar
from .ui.typeface import apply_plugin_font, heading_font, monospace_font
from .ui.version_label import VersionLabel


def _scroll_area(widget: QWidget) -> QScrollArea:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    scroll.setWidget(widget)
    return scroll


def _bound_scroll(widget: QWidget, maximum_height: int) -> QScrollArea:
    scroll = _scroll_area(widget)
    scroll.setMaximumHeight(maximum_height)
    scroll.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    return scroll


def _page_scroll(widget: QWidget) -> QScrollArea:
    scroll = _scroll_area(widget)
    scroll.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
    return scroll


def _available_area(widget: QWidget) -> QRect | None:
    screen = widget.screen() or QGuiApplication.primaryScreen()
    if screen is None:
        return None
    return screen.availableGeometry()


def _is_cancel(message: str) -> bool:
    for language in ("fa", "en"):
        if message in {
            text("chat.canceled", language=language),
            text("status.generate_canceled", language=language),
            text("status.refine_canceled", language=language),
            text("connection.canceled", language=language),
        }:
            return True
    return False


def _is_syntax(message: str) -> bool:
    for language in ("fa", "en"):
        sample = text("scan.syntax", language=language, line="0")
        head, _tail = sample.split("0", 1)
        if head and message.startswith(head):
            return True
    return False


_ACTION_TIPS = {"run": "tip.run", "filter": "tip.filter", "toolbox": "tip.open"}


class AssistantTab(QWidget):
    """درخواست، خروجی، و اتصال مدل مخصوص همین تب."""

    def __init__(
        self,
        profile_id: str,
        title_key: str,
        hint_key: str,
        action_key: str,
        action_role: str,
        with_layer: bool = False,
        mono_output: bool = True,
        examples: tuple[tuple[str, str], ...] = (),
        undo_filter: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._hint_key = hint_key
        self._action_key = action_key
        self._example_keys = examples
        self._mono_output = mono_output
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        self.profile_id = profile_id
        self.connection = ConnectionBox(profile_id, title_key)
        self.connection_scroll = _bound_scroll(self.connection, 240)
        layout.addWidget(self.connection_scroll)

        self.layer_label: QLabel | None = None
        self.layer_combo: QgsMapLayerComboBox | None = None
        if with_layer:
            self.layer_label = QLabel()
            layout.addWidget(self.layer_label)
            self.layer_combo = QgsMapLayerComboBox()
            self.layer_combo.setFilters(Qgis.LayerFilter.VectorLayer)
            self.layer_combo.currentTextChanged.connect(self._sync_layer_direction)
            self._sync_layer_direction(self.layer_combo.currentText())
            layout.addWidget(self.layer_combo)

        self.prompt = PromptEdit(text(hint_key))
        self.prompt.setMinimumHeight(48)
        draft = load_draft(profile_id)
        if draft:
            self.prompt.setPlainText(draft)
        bind_direction(self.prompt, "rtl", top=True, rtl_if_present=True)
        self.sample_buttons: list[tuple[QPushButton, str, str]] = []
        if examples:
            samples = QHBoxLayout()
            for label_key, text_key in examples:
                button = QPushButton(text(label_key))
                button.setAutoDefault(False)
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                samples.addWidget(button)
                self.sample_buttons.append((button, label_key, text_key))
            samples.addStretch(1)
            layout.addLayout(samples)

        self.output = QPlainTextEdit()
        self.output.setMinimumHeight(96)
        self.algorithm_ids: list[str] = []
        if mono_output:
            self.output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            self.output.setFont(monospace_font())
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

        self.generate_button = QPushButton(text("button.generate"))
        self.action_button = QPushButton(text(action_key))
        self.refine_button = QPushButton(text("button.refine"))
        self.history_button = QPushButton(text("button.history"))
        self.history_menu = QMenu(self.history_button)
        self.history_button.setMenu(self.history_menu)
        self.undo_button: QPushButton | None = None
        if undo_filter:
            self.undo_button = QPushButton(text("button.undo"))
        self.copy_button = QPushButton(text("button.copy"))
        self.clear_button = QPushButton(text("button.clear"))
        self.action_role = action_role
        actions = QGridLayout()
        styled: list[tuple[QPushButton, str]] = [
            (self.generate_button, "generate"),
            (self.action_button, action_role),
            (self.refine_button, "refine"),
            (self.history_button, "history"),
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
        self.sync_action_enabled()

    def sync_action_enabled(self) -> None:
        """Keep Run / Filter / Open disabled until there is output to act on."""
        if getattr(self, "_session_locked", False):
            self.action_button.setEnabled(False)
            self.refine_button.setEnabled(False)
            self.copy_button.setEnabled(False)
            return
        has_output = bool(self.output.toPlainText().strip() or self.algorithm_ids)
        self.action_button.setEnabled(has_output)
        self.refine_button.setEnabled(bool(self.output.toPlainText().strip()))
        self.copy_button.setEnabled(bool(self.output.toPlainText().strip()))

    def set_session_locked(
        self,
        locked: bool,
        *,
        owner: bool = False,
        allow_cancel_generate: bool = False,
    ) -> None:
        """Lock controls while another operation runs; owner may keep Cancel."""
        self._session_locked = locked
        self._session_owner = owner and locked
        self.prompt.setReadOnly(locked)
        self.output.setReadOnly(locked)
        if self.layer_combo is not None:
            self.layer_combo.setEnabled(not locked)
        for button, _label_key, _text_key in self.sample_buttons:
            button.setEnabled(not locked)
        self.clear_button.setEnabled(not locked)
        if self.undo_button is not None:
            self.undo_button.setEnabled(not locked)
        self.history_button.setEnabled(not locked)
        self.refine_button.setEnabled(
            (not locked) and bool(self.output.toPlainText().strip())
        )
        if locked and not owner:
            self.generate_button.setEnabled(False)
            self.connection.set_session_locked(True)
        elif locked and owner:
            # ConnectionBox keeps its own Cancel while testing.
            self.connection.set_session_locked(True)
            self.generate_button.setEnabled(allow_cancel_generate)
        else:
            self.connection.set_session_locked(False)
            self.generate_button.setEnabled(True)
        self.sync_action_enabled()

    def retranslate(self) -> None:
        """Switch this tab's labels, samples, and text direction."""
        self.connection.retranslate()
        self.connection_scroll.setLayoutDirection(ui_layout_direction())
        if self.layer_label is not None:
            set_rtl_label(self.layer_label, text("field.layer"))
        self.prompt.set_hint(text(self._hint_key))
        refresh_direction(self.prompt)
        refresh_direction(self.output)
        for button, label_key, text_key in self.sample_buttons:
            button.setText(text(label_key))
            button.setToolTip(rtl_tooltip(text(text_key)))
            self._retarget_sample(text_key)
        if not self.connection.is_testing():
            self.generate_button.setText(text("button.generate"))
        self.generate_button.setToolTip(rtl_tooltip(text("tip.generate")))
        self.refine_button.setText(text("button.refine"))
        self.refine_button.setToolTip(rtl_tooltip(text("tip.refine")))
        self.action_button.setText(text(self._action_key))
        self.action_button.setToolTip(rtl_tooltip(text(_ACTION_TIPS[self.action_role])))
        if self.undo_button is not None:
            self.undo_button.setText(text("button.undo"))
            self.undo_button.setToolTip(rtl_tooltip(text("tip.undo")))
        self.history_button.setText(text("button.history"))
        self.history_button.setToolTip(rtl_tooltip(text("tip.history")))
        self.copy_button.setText(text("button.copy"))
        self.copy_button.setToolTip(rtl_tooltip(text("tip.copy")))
        self.clear_button.setText(text("button.clear"))
        self.clear_button.setToolTip(rtl_tooltip(text("tip.clear")))

    def _retarget_sample(self, text_key: str) -> None:
        current = self.prompt.toPlainText()
        for language in ("fa", "en"):
            if current == text(text_key, language=language):
                self.prompt.setPlainText(text(text_key))
                return

    def abort_connection_test(self) -> None:
        self.connection.abort()

    def _sync_layer_direction(self, text: str) -> None:
        if self.layer_combo is not None:
            apply_widget_direction(self.layer_combo, text, default="rtl")


class GeoAssistantDockWidget(QDockWidget):
    """پنل راست‌چین. تب کد و تب عبارت هر کدام یک مدل جدا دارند."""

    closingPlugin = pyqtSignal()
    languageChanged = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        load_language()
        super().__init__(text("heading"), parent)
        self.setObjectName("GeoAssistantDockWidget")
        unlock_secrets_if_needed()
        self._generating = False
        self._refining = False
        self._running = False
        self._busy_tab: AssistantTab | None = None
        self._progress_key = "progress.generate"
        self._sent_prompt: dict[str, str] = {}
        self._failure: dict[str, str] = {}
        self._status_mode = "key"
        self._status_key = "status.ready"
        self._status_values: dict[str, object] = {}
        self._status_owner: ConnectionBox | None = None
        self._scan_source = ""
        self._fitting = False
        self._status_clear = QTimer(self)
        self._status_clear.setSingleShot(True)
        self._status_clear.timeout.connect(self._clear_ephemeral_status)

        body = QWidget()
        self._body = body
        layout = QVBoxLayout(body)
        layout.setContentsMargins(6, 6, 6, 6)

        self.heading = QLabel()
        self.heading.setObjectName("geoAssistantHeading")
        self.version_label = VersionLabel(kind="chrome")
        self.languages = LanguageSwitch()
        self.languages.changed.connect(self._change_language)
        heading_row = QHBoxLayout()
        heading_row.setSpacing(6)
        heading_row.addWidget(self.heading, 1)
        heading_row.addWidget(
            self.version_label, 0, Qt.AlignmentFlag.AlignVCenter
        )
        heading_row.addWidget(self.languages, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(heading_row)

        self.step_bar = StepBar()
        layout.addWidget(self.step_bar)
        self._step_generated = {
            PROFILE_CODE: False,
            PROFILE_EXPRESSION: False,
            PROFILE_PROCESSING: False,
        }
        self._step_done = {
            PROFILE_CODE: False,
            PROFILE_EXPRESSION: False,
            PROFILE_PROCESSING: False,
        }

        self.code_tab = AssistantTab(
            PROFILE_CODE,
            "title.code",
            "hint.code",
            "button.run",
            "run",
            with_layer=True,
            examples=(
                ("sample.area", "sample.area.text"),
                ("sample.copy", "sample.copy.text"),
                ("sample.fields", "sample.fields.text"),
            ),
        )
        self.expression_tab = AssistantTab(
            PROFILE_EXPRESSION,
            "title.expression",
            "hint.expression",
            "button.filter",
            "filter",
            with_layer=True,
            examples=(
                ("sample.population", "sample.population.text"),
                ("sample.hectare", "sample.hectare.text"),
                ("sample.selected", "sample.selected.text"),
            ),
            undo_filter=True,
        )
        self.processing_tab = AssistantTab(
            PROFILE_PROCESSING,
            "title.processing",
            "hint.processing",
            "button.open",
            "toolbox",
            with_layer=True,
            mono_output=False,
            examples=(
                ("sample.buffer", "sample.buffer.text"),
                ("sample.distance", "sample.distance.text"),
                ("sample.clip", "sample.clip.text"),
            ),
        )

        self.help_tab = HelpPanel()
        self.tabs = QTabWidget()
        self.tabs.addTab(self.code_tab, text("tab.code"))
        self.tabs.addTab(self.expression_tab, text("tab.expression"))
        self.tabs.addTab(self.processing_tab, text("tab.processing"))
        self.tabs.addTab(self.help_tab, text("tab.help"))
        self.tabs.currentChanged.connect(self._on_tab_changed)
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
        self.show_status("status.ready", "plain")
        self.status_scroll = _bound_scroll(self.status, 84)
        layout.addWidget(self.status_scroll)

        for tab in self._all_tabs():
            tab.connection.reported.connect(self.set_status)
            tab.connection.appliedAll.connect(self._reload_connections)
            tab.connection.busyChanged.connect(self._on_connection_busy)
            tab.generate_button.clicked.connect(self.generate)
            tab.refine_button.clicked.connect(self.refine)
            tab.action_button.clicked.connect(self.run_action)
            tab.copy_button.clicked.connect(self.copy_output)
            tab.clear_button.clicked.connect(self.clear_current)
            tab.output.textChanged.connect(tab.sync_action_enabled)
            tab.prompt.textChanged.connect(
                lambda current=tab: self._persist_draft(current)
            )
            for button, _label_key, text_key in tab.sample_buttons:
                button.clicked.connect(
                    lambda _checked=False, current=tab, sample=text_key: (
                        self._use_sample(current, sample)
                    )
                )
            if tab.undo_button is not None:
                tab.undo_button.clicked.connect(self.undo_filter)
            tab.history_menu.aboutToShow.connect(
                lambda current=tab: self._fill_history_menu(current)
            )
        self._page = _page_scroll(body)
        self.setWidget(self._page)
        apply_plugin_font(body)
        self.heading.setFont(heading_font(body.font().pointSize()))
        for tab in self._all_tabs():
            if tab._mono_output:
                tab.output.setFont(monospace_font())
                tab.output.setStyleSheet(
                    "QPlainTextEdit {"
                    " font-family: Consolas, 'Courier New', monospace;"
                    "}"
                )
        self.topLevelChanged.connect(lambda _floating: self._fit_available_screen())
        self.retranslate()
        self._restore_last_tab()
        self._offer_first_run_guide()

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

    def minimumSizeHint(self) -> QSize:
        """Stay short enough for QGIS to keep the dock above the taskbar."""
        return QSize(280, 180)

    def sizeHint(self) -> QSize:
        area = _available_area(self)
        if area is None:
            return QSize(380, 520)
        return QSize(
            min(400, max(280, area.width() // 3)),
            min(640, max(320, area.height() - 48)),
        )

    def showEvent(self, event) -> None:
        super().showEvent(event)
        QTimer.singleShot(0, self._fit_available_screen)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit_available_screen()

    def moveEvent(self, event) -> None:
        super().moveEvent(event)
        self._fit_available_screen()

    def _fit_available_screen(self) -> None:
        """Keep a floating dock inside the screen area above the taskbar."""
        if self._fitting or not self.isVisible() or not self.isFloating():
            return
        area = _available_area(self)
        if area is None:
            return
        frame = self.frameGeometry()
        left, top, width, height = fit_frame(
            frame.x(),
            frame.y(),
            frame.width(),
            frame.height(),
            area.x(),
            area.y(),
            area.width(),
            area.height(),
        )
        if (left, top, width, height) == (
            frame.x(),
            frame.y(),
            frame.width(),
            frame.height(),
        ):
            return
        geo = self.geometry()
        self._fitting = True
        self.setGeometry(
            left + geo.x() - frame.x(),
            top + geo.y() - frame.y(),
            max(280, width - (frame.width() - geo.width())),
            max(180, height - (frame.height() - geo.height())),
        )
        self._fitting = False

    def set_status(self, message: str, tone: str = "alert", key: str = "") -> None:
        owner = self.sender()
        self._status_owner = owner if isinstance(owner, ConnectionBox) else None
        self._status_mode = "mirror" if self._status_owner is not None else "text"
        self._status_plain = message
        self._status_tone = tone
        if key:
            self._status_key = key
        self._paint_status()
        self._arm_status_clear(tone, key or None)

    def show_status(self, key: str, tone: str = "alert", **values: object) -> None:
        """Show a catalog message that can be rendered again after a language switch."""
        self._status_mode = "key"
        self._status_key = key
        self._status_values = values
        self._status_owner = None
        self._status_plain = text(key, **values)
        self._status_tone = tone
        self._paint_status()
        self._arm_status_clear(tone, key)

    def _arm_status_clear(self, tone: str, key: str | None = None) -> None:
        """Schedule Ready for short success notices; keep errors and guides."""
        self._status_clear.stop()
        if self._generating or self._running:
            return
        if should_auto_clear(tone, key):
            self._status_clear.start(STATUS_CLEAR_MS)

    def _clear_ephemeral_status(self) -> None:
        """Return the status line to Ready after a brief success message."""
        if self._generating or self._running:
            return
        key = self._status_key if self._status_mode in {"key", "mirror", "text"} else None
        if not should_auto_clear(self._status_tone, key):
            return
        if self._status_owner is not None:
            self._status_owner.clear_ephemeral_result()
        self.show_status("status.ready", "plain")

    def retranslate(self) -> None:
        """Apply the active language to the dock, including the visible status."""
        self.setWindowTitle(text("heading"))
        direction = ui_layout_direction()
        self.setLayoutDirection(direction)
        self._body.setLayoutDirection(direction)
        self._page.setLayoutDirection(direction)
        self.status_scroll.setLayoutDirection(direction)
        set_rtl_label(self.heading, text("heading"))
        self.version_label.retranslate()
        self.languages.retranslate()
        self._refresh_step_bar()
        self.tabs.setTabText(0, text("tab.code"))
        self.tabs.setTabText(1, text("tab.expression"))
        self.tabs.setTabText(2, text("tab.processing"))
        self.tabs.setTabText(3, text("tab.help"))
        self.tabs.setTabToolTip(0, rtl_tooltip(text("tab.code.tip")))
        self.tabs.setTabToolTip(1, rtl_tooltip(text("tab.expression.tip")))
        self.tabs.setTabToolTip(2, rtl_tooltip(text("tab.processing.tip")))
        self.tabs.setTabToolTip(3, rtl_tooltip(text("tab.help.tip")))
        for tab in self._all_tabs():
            tab.retranslate()
        self.help_tab.retranslate()
        self._refresh_status()

    def _change_language(self, code: str) -> None:
        remember_language(code)
        self.retranslate()
        self.languageChanged.emit(code)

    def _refresh_status(self) -> None:
        if self._generating:
            self._status_plain = self._busy_text()
            self._status_tone = "info"
        elif self._status_mode == "key":
            self._status_plain = text(self._status_key, **self._status_values)
        elif self._status_mode == "mirror" and self._status_owner is not None:
            self._status_plain, self._status_tone = self._status_owner.current_result()
        elif self._status_mode == "chat":
            message = self._chat.last_message()
            if message:
                self._status_plain = message
        elif self._status_mode == "scan" and self._scan_source:
            warnings = scan_code(self._scan_source)
            if warnings:
                self._status_plain = warnings[0]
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
        set_message_label(self.status, self._status_plain, top=True, color=color)
        self.status.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )

    def _status_menu(self, pos) -> None:
        menu = QMenu(self.status)
        menu.setLayoutDirection(ui_layout_direction())
        menu.addAction(text("status.copy_menu"), self._copy_status)
        menu.exec(self.status.mapToGlobal(pos))

    def _copy_status(self) -> None:
        selected = self.status.selectedText().strip()
        QApplication.clipboard().setText(selected or self._status_plain)

    def generate(self) -> None:
        """Ask the current tab's model to write code or an expression."""
        if self._generating:
            self._cancel_generate()
            return
        if self._session_busy():
            self.show_status("status.busy_locked", "plain")
            return
        tab = self._current_tab()
        user_prompt = tab.prompt.toPlainText().strip()
        if not user_prompt:
            self.show_status("status.need_prompt")
            return
        base_url = tab.connection.base_url.text().strip()
        model = tab.connection.model.currentText().strip()
        if not base_url or not model:
            self.show_status("status.need_connection")
            return
        layer = self._layer_for_tab(tab)
        if layer is None:
            self.show_status("status.need_layer")
            return
        self._activate_layer(layer)
        systems = {
            self.code_tab: code_system,
            self.expression_tab: expression_system,
            self.processing_tab: processing_system,
        }
        profile_id = tab.connection.profile_id
        note = followup_note(
            user_prompt,
            self._sent_prompt.get(profile_id, ""),
            self._failure.get(profile_id, ""),
        )
        prompt = user_prompt + note
        context = map_context(layer, include_active=False)
        if context:
            prompt += "\n\n" + context
        if tab is self.processing_tab:
            catalog = algorithm_catalog(user_prompt)
            if not catalog:
                self.show_status("status.no_processing")
                return
            prompt += "\n\nInstalled algorithms that match the request (id | name):\n"
            prompt += catalog
        self._sent_prompt[profile_id] = user_prompt
        self._start_model_request(
            tab,
            base_url,
            model,
            prompt,
            systems[tab](),
            "progress.fix" if note else "progress.generate",
            refining=False,
        )

    def refine(self) -> None:
        """Revise the current output. Does not run, filter, or open a tool."""
        if self._generating:
            self.show_status("status.busy_locked", "plain")
            return
        if self._session_busy():
            self.show_status("status.busy_locked", "plain")
            return
        tab = self._current_tab()
        profile_id = tab.connection.profile_id
        original = original_request(
            self._sent_prompt.get(profile_id, ""),
            tab.prompt.toPlainText(),
        )
        output = tab.output.toPlainText()
        blocked = refine_block_key(original, output, "pending")
        if blocked:
            self.show_status(
                blocked,
                "plain" if blocked == "status.need_output" else "guide",
            )
            return
        base_url = tab.connection.base_url.text().strip()
        model = tab.connection.model.currentText().strip()
        if not base_url or not model:
            self.show_status("status.need_connection")
            return
        layer = self._layer_for_tab(tab)
        if layer is None:
            self.show_status("status.need_layer")
            return
        instruction = ask_refine_instruction(self)
        if instruction is None:
            return
        blocked = refine_block_key(original, output, instruction)
        if blocked:
            self.show_status(blocked, "plain")
            return
        self._activate_layer(layer)
        systems = {
            self.code_tab: code_system,
            self.expression_tab: expression_system,
            self.processing_tab: processing_system,
        }
        catalog = ""
        if tab is self.processing_tab:
            catalog = algorithm_catalog(f"{original}\n{instruction}")
            if not catalog:
                self.show_status("status.no_processing")
                return
        prompt = refine_user_text(
            original=original,
            output=output,
            instruction=instruction,
            failure=self._failure.get(profile_id, ""),
            context=map_context(layer, include_active=False),
            catalog=catalog,
        )
        self._sent_prompt[profile_id] = original
        self._start_model_request(
            tab,
            base_url,
            model,
            prompt,
            systems[tab](),
            "progress.refine",
            refining=True,
        )

    def _start_model_request(
        self,
        tab: AssistantTab,
        base_url: str,
        model: str,
        prompt: str,
        system_text: str,
        progress_key: str,
        *,
        refining: bool,
    ) -> None:
        """Lock the dock and send one chat completion."""
        self._generating = True
        self._refining = refining
        self._busy_tab = tab
        self._progress_key = progress_key
        self._set_generate_busy(True)
        self._status_mode = "progress"
        self._status_plain = self._busy_text()
        self._status_tone = "info"
        self._paint_status()
        self._chat.start(
            base_url,
            tab.connection.api_key.text().strip(),
            model,
            prompt,
            system_text,
        )

    def run_action(self) -> None:
        """Run reviewed code, or apply the expression as a layer filter."""
        if self._session_busy():
            self.show_status("status.busy_locked", "plain")
            return
        tab = self._current_tab()
        if not tab.action_button.isEnabled():
            self.show_status("status.need_output", "plain")
            return
        payload = tab.output.toPlainText().strip()
        if tab is self.code_tab:
            layer = self._layer_for_tab(tab)
            if layer is None:
                self.show_status("status.need_layer")
                return
            self._activate_layer(layer)
            self._run_code(payload)
            return
        if tab is self.processing_tab:
            self._open_processing(tab, payload)
            return
        layer = self._layer_for_tab(tab)
        ok, message = apply_subset(layer, payload)
        if ok:
            self._clear_failure(tab)
            self._remember_tab_action(tab, "filter")
            self._set_step_progress(tab, generated=True, completed=True)
        else:
            self._remember_failure(tab, message)
        self._show_known(message, "ok" if ok else "alert")

    def undo_filter(self) -> None:
        """Restore the subset saved before the latest filter on the chosen layer."""
        if self._session_busy():
            self.show_status("status.busy_locked", "plain")
            return
        tab = self.expression_tab
        layer = self._layer_for_tab(tab)
        ok, message = restore_previous_subset(layer)
        self._show_known(message, "ok" if ok else "alert")

    def _use_sample(self, tab: AssistantTab, text_key: str) -> None:
        if self._session_busy():
            self.show_status("status.busy_locked", "plain")
            return
        tab.prompt.setPlainText(text(text_key))
        self._persist_draft(tab)
        self.show_status("status.sample_applied", "plain")

    def _layer_for_tab(self, tab: AssistantTab) -> QgsVectorLayer | None:
        """Return the vector layer this tab should use, or None."""
        if tab.layer_combo is not None:
            layer = tab.layer_combo.currentLayer()
            return layer if isinstance(layer, QgsVectorLayer) else None
        return active_vector_layer()

    def _activate_layer(self, layer: QgsVectorLayer) -> None:
        """Make the tab's chosen layer the QGIS active layer before code uses it."""
        from qgis.utils import iface

        if iface is not None:
            iface.setActiveLayer(layer)

    def _set_step_progress(
        self, tab: AssistantTab, *, generated: bool, completed: bool
    ) -> None:
        self._step_generated[tab.profile_id] = generated
        self._step_done[tab.profile_id] = completed
        self._refresh_step_bar()

    def _refresh_step_bar(self) -> None:
        widget = self.tabs.currentWidget()
        if not isinstance(widget, AssistantTab):
            self.step_bar.setVisible(False)
            return
        tab = widget
        self.step_bar.setVisible(True)
        action_keys = {
            self.code_tab: "button.run",
            self.expression_tab: "button.filter",
            self.processing_tab: "button.open",
        }
        self.step_bar.set_step2_key(action_keys.get(tab, "button.run"))
        self.step_bar.retranslate()
        self.step_bar.set_progress(
            generated=self._step_generated.get(tab.profile_id, False),
            completed=self._step_done.get(tab.profile_id, False),
        )

    def _remember_tab_action(self, tab: AssistantTab, kind: str) -> None:
        remember_action(
            tab.profile_id,
            tab.prompt.toPlainText(),
            tab.output.toPlainText(),
            kind,
        )

    def _fill_history_menu(self, tab: AssistantTab) -> None:
        menu = tab.history_menu
        menu.clear()
        menu.setLayoutDirection(ui_layout_direction())
        records = load_history(tab.profile_id)
        if not records:
            empty = menu.addAction(text("history.empty"))
            empty.setEnabled(False)
            return
        for record in records:
            action = menu.addAction(preview_label(record))
            action.triggered.connect(
                lambda _checked=False, current=tab, item=record: self._restore_history(
                    current, item
                )
            )

    def _restore_history(self, tab: AssistantTab, record) -> None:
        if self._session_busy():
            self.show_status("status.busy_locked", "plain")
            return
        tab.prompt.setPlainText(record.prompt)
        tab.output.setPlainText(record.output)
        self._sent_prompt[tab.connection.profile_id] = record.prompt
        tab.sync_action_enabled()
        self._persist_draft(tab)
        self._set_step_progress(
            tab,
            generated=bool(record.output.strip()),
            completed=False,
        )
        self.show_status("history.restored", "ok")

    def _persist_draft(self, tab: AssistantTab) -> None:
        save_draft(tab.profile_id, tab.prompt.toPlainText())

    def _reload_connections(self) -> None:
        sender = self.sender()
        for tab in self._all_tabs():
            if tab.connection is sender:
                continue
            tab.connection.reload_from_settings()

    def _restore_last_tab(self) -> None:
        tab_id = load_last_tab()
        mapping = {
            PROFILE_CODE: 0,
            PROFILE_EXPRESSION: 1,
            PROFILE_PROCESSING: 2,
            "help": 3,
        }
        self.tabs.setCurrentIndex(mapping.get(tab_id, 0))

    def _on_tab_changed(self, index: int) -> None:
        ids = (PROFILE_CODE, PROFILE_EXPRESSION, PROFILE_PROCESSING, "help")
        if 0 <= index < len(ids):
            save_last_tab(ids[index])
        self._refresh_step_bar()
        if index < 3:
            self._offer_first_run_guide()

    def _offer_first_run_guide(self) -> None:
        if self._session_busy():
            return
        tab = self._current_tab()
        if tab.connection.has_usable_connection():
            return
        if self._status_mode == "key" and self._status_key in {
            "status.ready",
            "status.first_run",
        }:
            self.show_status("status.first_run", "guide")

    def _show_known(self, message: str, tone: str) -> None:
        key = key_for(message)
        if key:
            self.show_status(key, tone)
            return
        self._status_mode = "text"
        self._status_plain = message
        self._status_tone = tone
        self._status_owner = None
        self._paint_status()

    def _remember_failure(self, tab: AssistantTab, failure: str) -> None:
        self._failure[tab.connection.profile_id] = failure

    def _clear_failure(self, tab: AssistantTab) -> None:
        self._failure.pop(tab.connection.profile_id, None)

    def copy_output(self) -> None:
        payload = self._current_tab().output.toPlainText()
        if not payload.strip():
            self.show_status("status.nothing_to_copy")
            return
        QApplication.clipboard().setText(payload)
        self.show_status("status.copied", "plain")

    def clear_current(self) -> None:
        if self._session_busy():
            self.show_status("status.busy_locked", "plain")
            return
        tab = self._current_tab()
        tab.prompt.clear()
        tab.output.clear()
        tab.algorithm_ids = []
        self._sent_prompt.pop(tab.connection.profile_id, None)
        tab.sync_action_enabled()
        self._persist_draft(tab)
        self._set_step_progress(tab, generated=False, completed=False)
        self.show_status("status.cleared", "plain")

    def abort_work(self) -> None:
        if self._running:
            self.show_status("status.run_no_cancel", "plain")
            return
        for tab in self._all_tabs():
            tab.abort_connection_test()
        if self._generating:
            self._cancel_generate()

    def _on_connection_busy(self, _busy: bool) -> None:
        self._apply_session_lock()

    def _session_busy(self) -> bool:
        if self._generating or self._running:
            return True
        return any(tab.connection.is_testing() for tab in self._all_tabs())

    def _busy_owner_tab(self) -> AssistantTab | None:
        if self._generating and self._busy_tab is not None:
            return self._busy_tab
        if self._running:
            return self.code_tab
        for tab in self._all_tabs():
            if tab.connection.is_testing():
                return tab
        return None

    def _apply_session_lock(self) -> None:
        """Freeze other tabs and side actions while one operation is in flight."""
        busy = self._session_busy()
        owner = self._busy_owner_tab()
        self.languages.setEnabled(not busy)
        current = self.tabs.currentWidget()
        for index in range(self.tabs.count()):
            widget = self.tabs.widget(index)
            if not busy:
                self.tabs.setTabEnabled(index, True)
            else:
                self.tabs.setTabEnabled(index, widget is current)
        for tab in self._all_tabs():
            is_owner = owner is tab
            tab.set_session_locked(
                busy,
                owner=is_owner,
                allow_cancel_generate=bool(
                    is_owner and self._generating and not self._running
                ),
            )
        if not busy:
            for tab in self._all_tabs():
                if not tab.connection.is_testing():
                    style_button(tab.generate_button, "generate")
                    tab.generate_button.setText(text("button.generate"))

    def closeEvent(self, event) -> None:
        for tab in self._all_tabs():
            self._persist_draft(tab)
        widget = self.tabs.currentWidget()
        if isinstance(widget, AssistantTab):
            save_last_tab(widget.profile_id)
        elif widget is self.help_tab:
            save_last_tab("help")
        self.abort_work()
        self.closingPlugin.emit()
        event.accept()

    def _on_chat_finished(self, ok: bool, message: str, content: str) -> None:
        tab = self._busy_tab
        kind = "refine" if self._refining else "generate"
        self._generating = False
        self._refining = False
        self._set_generate_busy(False)
        if not ok or tab is None:
            if tab is not None and not _is_cancel(message):
                self._remember_failure(tab, message)
            self._status_mode = "chat"
            self._status_plain = self._chat.last_message() or message
            self._status_tone = "alert"
            self._status_owner = None
            self._paint_status()
            return
        self._clear_failure(tab)
        truncated = key_for(message) == "chat.truncated"
        if tab is self.code_tab:
            code, explanation = split_fenced(content)
            tab.output.setPlainText(code)
            tab.sync_action_enabled()
            self._remember_tab_action(tab, kind)
            self._set_step_progress(tab, generated=True, completed=False)
            if truncated:
                self.show_status("chat.truncated", "guide")
            elif explanation:
                self._show_known(explanation, "guide")
            else:
                self.show_status("status.code_ready", "guide")
            return
        if tab is self.processing_tab:
            self._show_processing_plan(tab, content)
            tab.sync_action_enabled()
            self._remember_tab_action(tab, kind)
            self._set_step_progress(tab, generated=True, completed=False)
            if truncated:
                self.show_status("chat.truncated", "guide")
            return
        expression, explanation = expression_from_reply(content)
        tab.output.setPlainText(expression)
        tab.sync_action_enabled()
        self._remember_tab_action(tab, kind)
        self._set_step_progress(tab, generated=True, completed=False)
        if truncated:
            self.show_status("chat.truncated", "guide")
        elif looks_like_field_calculator(expression):
            self.show_status("filter.not_subset", "alert")
        elif explanation:
            self._show_known(explanation, "guide")
        else:
            self.show_status("status.expression_ready", "guide")

    def _run_code(self, source: str) -> None:
        if not source:
            self.show_status("status.need_code")
            return
        warnings = scan_code(source)
        if warnings and _is_syntax(warnings[0]):
            self._remember_failure(self.code_tab, warnings[0])
            self._scan_source = source
            self._status_mode = "scan"
            self._status_plain = warnings[0]
            self._status_tone = "alert"
            self._status_owner = None
            self._paint_status()
            return
        if not confirm_run(self, warnings):
            self.show_status("status.run_canceled")
            return
        self._progress_key = "progress.run"
        self._set_run_busy(True)
        self._show_busy()
        QApplication.processEvents()
        try:
            ok, report = run_console_code(source)
        finally:
            self._set_run_busy(False)
        if ok:
            self._clear_failure(self.code_tab)
            self._remember_tab_action(self.code_tab, "run")
            self._set_step_progress(self.code_tab, generated=True, completed=True)
        else:
            self._remember_failure(self.code_tab, report)
        summary_key = "dialog.result.ok" if ok else "dialog.result.failed"
        if report == text("run.silent") or len(report) > 180:
            self.show_status(summary_key, "guide" if ok else "alert")
        else:
            self._status_mode = "text"
            self._status_plain = report
            self._status_tone = "guide" if ok else "alert"
            self._status_owner = None
            self._paint_status()
        show_run_report(self, ok, report)

    def _cancel_generate(self) -> None:
        refining = self._refining
        self._chat.abort()
        self._generating = False
        self._refining = False
        self._set_generate_busy(False)
        self.show_status(
            "status.refine_canceled" if refining else "status.generate_canceled",
            "plain",
        )

    def _on_chat_progress(self, ratio: float, key: str) -> None:
        self.progress.set_ratio(ratio)
        if key:
            self._progress_key = key
            self._show_busy()

    def _on_elapsed(self, _seconds: int) -> None:
        if (self._generating or self._running) and self._progress_key:
            self._show_busy()

    def _busy_text(self) -> str:
        label = text(self._progress_key)
        seconds = self.progress.elapsed()
        if seconds <= 0:
            return label
        return text("progress.elapsed", label=label, seconds=persian_digits(seconds))

    def _show_busy(self) -> None:
        self._status_mode = "progress"
        self._status_plain = self._busy_text()
        self._status_tone = "info"
        self._status_owner = None
        self._paint_status()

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
            self._remember_failure(tab, text("status.no_tool_saved"))
            self.show_status("status.no_tool")
            return
        note = overview or text("status.plan_ready")
        if rejected:
            separator = "، " if text("status.plan_rejected").find("،") >= 0 else ", "
            note = text(
                "status.plan_rejected",
                note=note,
                ids=separator.join(rejected[:8]),
            )
        self._show_known(note, "guide")

    def _open_processing(self, tab: AssistantTab, text: str) -> None:
        algorithm_ids = list(tab.algorithm_ids)
        if not algorithm_ids:
            parsed, _overview = processing_steps(text)
            accepted, _rejected = accept_installed(parsed)
            algorithm_ids = [algorithm_id for algorithm_id, _reason in accepted]
            tab.algorithm_ids = algorithm_ids
        if not algorithm_ids:
            self.show_status("status.no_tool_output")
            return
        chosen = self._choose_algorithm(algorithm_ids)
        if not chosen:
            self.show_status("status.open_canceled", "plain")
            return
        ok, message = open_algorithm_dialog(chosen)
        if ok:
            self._remember_tab_action(tab, "open")
            self._set_step_progress(tab, generated=True, completed=True)
        self._show_known(message, "guide" if ok else "alert")

    def _choose_algorithm(self, algorithm_ids: list[str]) -> str:
        if len(algorithm_ids) == 1:
            return algorithm_ids[0]
        dialog = QDialog(self)
        dialog.setWindowTitle(text("dialog.tool.title"))
        dialog.setLayoutDirection(ui_layout_direction())
        layout = QVBoxLayout(dialog)
        label = QLabel()
        set_rtl_label(label, text("dialog.tool.body"), top=True)
        label.setWordWrap(True)
        combo = QComboBox()
        for algorithm_id in algorithm_ids:
            title = algorithm_label(algorithm_id) or algorithm_id
            combo.addItem(f"{title} — {algorithm_id}", algorithm_id)
        force_ltr(combo)
        open_button = QPushButton(text("button.open_short"))
        cancel_button = QPushButton(text("button.dismiss"))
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
        owner = self._busy_tab
        if busy and owner is not None:
            owner.generate_button.setText(text("button.cancel"))
            style_button(owner.generate_button, "cancel")
        if busy:
            self.progress.start()
        else:
            self.progress.stop()
            self._busy_tab = None
        self._apply_session_lock()

    def _set_run_busy(self, busy: bool) -> None:
        """Show the busy bar while main-thread code runs; QGIS may pause."""
        self._running = busy
        if busy:
            self.progress.start()
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            self._apply_session_lock()
            return
        self.progress.stop()
        QApplication.restoreOverrideCursor()
        self._apply_session_lock()

    def _current_tab(self) -> AssistantTab:
        widget = self.tabs.currentWidget()
        if isinstance(widget, AssistantTab):
            return widget
        return self.code_tab
