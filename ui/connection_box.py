"""Connection form for one tab: its own URL, key, model, and test button."""

from urllib.parse import urlparse

from qgis.gui import QgsPasswordLineEdit
from qgis.PyQt.QtCore import QEvent, Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..core.connection_ready import connection_setup_error
from ..core.connection_test import ConnectionTester
from ..core.i18n import is_rtl, text
from ..core.notices import persian_digits
from ..core.presets import LOCAL_PRESETS
from ..core.profiles import (
    ProfileDraft,
    load_profile,
    save_profile,
    save_profile_to_all,
)
from ..core.urls import is_loopback, normalize_base_url, validate_base_url
from .bidi import (
    align_persian,
    apply_status_color,
    apply_widget_direction,
    bind_direction,
    force_ltr,
    refresh_direction,
    rtl_tooltip,
    set_rtl_label,
    ui_layout_direction,
)
from .busy_bar import BusyBar
from .buttons import restyle_buttons, style_button

_MODEL_LIMIT = 400


class ConnectionBox(QGroupBox):
    """Edit and test the model connection that belongs to one tab."""

    reported = pyqtSignal(str, str, str)  # message, tone, catalog key (may be empty)
    appliedAll = pyqtSignal()  # other tabs should reload from settings
    busyChanged = pyqtSignal(bool)  # connection test started/stopped

    def __init__(
        self, profile_id: str, title_key: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(text(title_key), parent)
        self.profile_id = profile_id
        self._title_key = title_key
        self._testing = False
        self._progress_key = ""
        self._result_plain = ""
        self._result_tone = "plain"
        self._result_mode = "key"
        self._result_key = "connection.test_hint"
        self._result_values: dict[str, object] = {}
        self._trimmed = False
        self._collapsed = False
        self._presets: list[tuple[QPushButton, str]] = []
        self.setObjectName(f"connectionBox_{profile_id}")
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)

        profile = load_profile(profile_id)
        self.base_url = QLineEdit()
        self.base_url.setObjectName(f"baseUrl_{profile_id}")
        self.base_url.setText(profile.base_url)
        self.base_url.setPlaceholderText("https://api.openai.com/v1")
        force_ltr(self.base_url)

        self.api_key = QgsPasswordLineEdit()
        self.api_key.setObjectName(f"apiKey_{profile_id}")
        self.api_key.setText(profile.api_key)
        force_ltr(self.api_key)

        self.model = QComboBox()
        self.model.setObjectName(f"model_{profile_id}")
        self.model.setEditable(True)
        self.model.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.model.setEditText(profile.model)
        self.model.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        line = self.model.lineEdit()
        if line is not None:
            line.setPlaceholderText("gpt-4o")
            force_ltr(line)
            bind_direction(line, "ltr")

        self.hint = QLabel()
        self.hint.setWordWrap(True)
        self.base_url.textChanged.connect(self._refresh_hint)

        self.save_button = QPushButton()
        self.save_button.setObjectName(f"saveConnection_{profile_id}")
        self.save_button.setAutoDefault(False)
        self.save_button.clicked.connect(self.save)
        style_button(self.save_button, "save")

        self.apply_all_button = QPushButton()
        self.apply_all_button.setObjectName(f"applyAllConnection_{profile_id}")
        self.apply_all_button.setAutoDefault(False)
        self.apply_all_button.clicked.connect(self.apply_to_all)
        style_button(self.apply_all_button, "apply_all")

        self.test_button = QPushButton()
        self.test_button.setObjectName(f"testConnection_{profile_id}")
        self.test_button.setAutoDefault(False)
        self.test_button.clicked.connect(self.toggle_test)
        style_button(self.test_button, "test")

        self.result = QLabel()
        self.result.setObjectName(f"connectionResult_{profile_id}")
        self.result.setWordWrap(True)
        self.result.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        initial_key, initial_tone = _initial_key(profile.key_storage)
        self._show_key(initial_key, initial_tone)

        self._summary = QLabel()
        self._summary.setWordWrap(True)
        self._edit_button = QPushButton()
        self._edit_button.setAutoDefault(False)
        self._edit_button.clicked.connect(lambda: self._set_collapsed(False))
        style_button(self._edit_button, "test")
        summary_row = QHBoxLayout()
        summary_row.addWidget(self._summary, 1)
        summary_row.addWidget(self._edit_button)
        self._summary_wrap = QWidget()
        self._summary_wrap.setLayout(summary_row)

        preset_row = QHBoxLayout()
        for name, url in LOCAL_PRESETS:
            button = QPushButton(name)
            button.setAutoDefault(False)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda _checked=False, preset=url: self._apply_preset(preset)
            )
            self._presets.append((button, url))
            preset_row.addWidget(button)
        preset_row.addStretch(1)

        self._form = QFormLayout()
        self._form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        self._form.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow
        )
        self._url_label = _named_label()
        self._key_label = _named_label()
        self._model_label = _named_label()
        self._form.addRow(self._url_label, self.base_url)
        self._form.addRow(self._key_label, self.api_key)
        self._form.addRow(self._model_label, self.model)

        buttons = QHBoxLayout()
        buttons.addWidget(self.test_button)
        buttons.addWidget(self.save_button)
        buttons.addWidget(self.apply_all_button)
        buttons.addStretch(1)

        self._details = QWidget()
        details = QVBoxLayout(self._details)
        details.setContentsMargins(0, 0, 0, 0)
        details.addLayout(preset_row)
        details.addLayout(self._form)
        details.addWidget(self.hint)
        self.progress = BusyBar()
        self.progress.elapsedSeconds.connect(self._on_elapsed)
        details.addLayout(buttons)
        details.addWidget(self.progress)

        layout = QVBoxLayout(self)
        layout.addWidget(self._summary_wrap)
        layout.addWidget(self._details)
        layout.addWidget(self.result)

        self._tester = ConnectionTester(self)
        self._tester.finished.connect(self._on_test_finished)
        self._tester.progressed.connect(self._on_progress)
        self.retranslate()
        self._set_collapsed(bool(profile.base_url.strip() and profile.model.strip()))

    def save(self) -> None:
        """Validate and store this tab's connection."""
        draft = self._validated_draft()
        if draft is None:
            return
        if not self._require_complete(draft):
            return
        warning = save_profile(draft, self)
        if warning == "key.not_saved":
            self._show_key(warning, "alert")
            return
        if warning:
            self._show_key(warning, "alert")
            return
        self._show_key("connection.saved_next", "ok")
        if draft.base_url and draft.model:
            self._set_collapsed(True)

    def apply_to_all(self) -> None:
        """Save this form onto all three work tabs."""
        draft = self._validated_draft()
        if draft is None:
            return
        if not self._require_complete(draft, apply_all=True):
            return
        warning = save_profile_to_all(draft, self)
        if warning == "key.not_saved":
            self._show_key(warning, "alert")
            return
        if warning and warning != "key.saved_plain":
            self._show_key(warning, "alert")
            return
        self.appliedAll.emit()
        if warning == "key.saved_plain":
            self._show_key("key.saved_plain", "alert")
        else:
            self._show_key("connection.applied_all", "ok")
        if draft.base_url and draft.model:
            self._set_collapsed(True)

    def reload_from_settings(self) -> None:
        """Refresh fields after another tab copied its connection here."""
        if self._testing:
            return
        profile = load_profile(self.profile_id)
        self.base_url.setText(profile.base_url)
        self.api_key.setText(profile.api_key)
        self.model.setEditText(profile.model)
        initial_key, initial_tone = _initial_key(profile.key_storage)
        self._result_mode = "key"
        self._result_key = initial_key
        self._result_values = {}
        self._paint_result(text(initial_key), initial_tone)
        self._set_collapsed(bool(profile.base_url.strip() and profile.model.strip()))

    def has_usable_connection(self) -> bool:
        """True when URL and model are both present in the form."""
        return bool(
            self.base_url.text().strip() and self.model.currentText().strip()
        )

    def _validated_draft(self) -> ProfileDraft | None:
        url = normalize_base_url(self.base_url.text())
        self.base_url.setText(url)
        if url:
            error = validate_base_url(url)
            if error:
                self._set_collapsed(False)
                self._show_revalidate(error)
                return None
        model = self.model.currentText().strip()
        self.model.setEditText(model)
        return ProfileDraft(
            self.profile_id, url, model, self.api_key.text().strip()
        )

    def _require_complete(self, draft: ProfileDraft, *, apply_all: bool = False) -> bool:
        """Block save/apply until URL, model, and key (if needed) are set."""
        problem = connection_setup_error(draft.base_url, draft.model, draft.api_key)
        if not problem:
            return True
        self._set_collapsed(False)
        if problem.startswith("connection.") or problem in {"url.empty", "chat.no_model"}:
            key = problem
            if apply_all and problem == "connection.need_all":
                key = "connection.need_all_apply"
            self._show_key(key, "alert")
        else:
            self._show_revalidate(problem)
        return False

    def toggle_test(self) -> None:
        """Start a test, or cancel the one that is already running."""
        if self._testing:
            self.abort()
            return
        url = normalize_base_url(self.base_url.text())
        self.base_url.setText(url)
        error = validate_base_url(url)
        if error:
            self._set_collapsed(False)
            self._show_revalidate(error)
            return
        self._set_collapsed(False)
        self._set_busy(True)
        self._progress_key = "progress.connect"
        self._show_key(self._progress_key, "info")
        self._tester.start(url, self.api_key.text().strip())

    def abort(self) -> None:
        """Cancel the running test and return the form to idle."""
        was_running = self._testing
        self._tester.abort()
        if was_running:
            self._set_busy(False)
            self._show_key("connection.canceled", "plain")

    def _on_test_finished(self, ok: bool, message: str, model_ids: object) -> None:
        self._set_busy(False)
        ids = (
            [item for item in model_ids if isinstance(item, str)]
            if isinstance(model_ids, list)
            else []
        )
        shown = ids[:_MODEL_LIMIT]
        if shown:
            current = self.model.currentText().strip()
            self.model.blockSignals(True)
            self.model.clear()
            self.model.addItems(shown)
            if current:
                self.model.setEditText(current)
            else:
                self.model.setCurrentIndex(0)
            self.model.blockSignals(False)
            line = self.model.lineEdit()
            if line is not None:
                apply_widget_direction(line, line.text(), default="ltr", top=False)
        self._trimmed = len(ids) > _MODEL_LIMIT
        self._result_mode = "tester"
        if ok:
            self._result_mode = "key"
            self._result_key = "connection.tested_next"
            self._result_values = {}
            self._show(text("connection.tested_next"), "ok", "connection.tested_next")
        else:
            self._show(self._tester_message(message), "alert")
        if ok and self.model.currentText().strip():
            self._set_collapsed(True)
        elif not ok:
            self._set_collapsed(False)

    def _on_progress(self, ratio: float, key: str) -> None:
        self.progress.set_ratio(ratio)
        if key and key != self._progress_key:
            self._progress_key = key
            self._show_progress()

    def _set_busy(self, busy: bool) -> None:
        self._testing = busy
        self.test_button.setText(text("button.cancel") if busy else text("button.test"))
        style_button(self.test_button, "cancel" if busy else "test")
        for widget in (
            self.base_url,
            self.api_key,
            self.model,
            self.save_button,
            self.apply_all_button,
        ):
            widget.setEnabled(not busy)
        for button, _url in self._presets:
            button.setEnabled(not busy)
        self._edit_button.setEnabled(not busy)
        if busy:
            self._progress_key = "progress.connect"
            self.progress.start()
        else:
            self.progress.stop()
        self.busyChanged.emit(busy)

    def set_session_locked(self, locked: bool) -> None:
        """Disable this form while another tab owns the session (unless testing)."""
        if self._testing:
            return
        enabled = not locked
        for widget in (
            self.base_url,
            self.api_key,
            self.model,
            self.save_button,
            self.apply_all_button,
            self.test_button,
            self._edit_button,
        ):
            widget.setEnabled(enabled)
        for button, _url in self._presets:
            button.setEnabled(enabled)

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            self._paint_result(self._result_plain, self._result_tone)
            restyle_buttons(self)

    def _apply_preset(self, url: str) -> None:
        self._set_collapsed(False)
        self.base_url.setText(url)
        self._show_key("connection.preset", "plain")

    def _on_elapsed(self, _seconds: int) -> None:
        if self._testing and self._progress_key:
            self._show_progress()

    def _show_progress(self) -> None:
        self._show(self._with_elapsed(text(self._progress_key)), "info")

    def _with_elapsed(self, label: str) -> str:
        seconds = self.progress.elapsed()
        if seconds <= 0:
            return label
        return text("progress.elapsed", label=label, seconds=persian_digits(seconds))

    def _set_collapsed(self, collapsed: bool) -> None:
        if self._testing:
            collapsed = False
        self._collapsed = collapsed
        self._details.setVisible(not collapsed)
        self._summary_wrap.setVisible(collapsed)
        if collapsed:
            set_rtl_label(self._summary, self._summary_text())

    def _summary_text(self) -> str:
        host = urlparse(self.base_url.text().strip()).hostname or text(
            "connection.no_host"
        )
        model = self.model.currentText().strip() or text("connection.no_model")
        return text("connection.summary", model=model, host=host)

    def _refresh_hint(self, *_args: object) -> None:
        host = urlparse(normalize_base_url(self.base_url.text())).hostname or ""
        key = "hint.cloud" if host and not is_loopback(host) else "hint.local"
        set_rtl_label(self.hint, text(key), top=True)

    def is_testing(self) -> bool:
        """Return True while the connection test is running."""
        return self._testing

    def retranslate(self) -> None:
        """Apply the active language to this form without clearing the fields."""
        self.setTitle(text(self._title_key))
        self.setLayoutDirection(ui_layout_direction())
        side = Qt.AlignmentFlag.AlignRight if is_rtl() else Qt.AlignmentFlag.AlignLeft
        self.setAlignment(side)
        self._form.setLabelAlignment(side | Qt.AlignmentFlag.AlignVCenter)
        set_rtl_label(self._url_label, text("field.url"))
        set_rtl_label(self._key_label, text("field.key"))
        set_rtl_label(self._model_label, text("field.model"))
        self._refresh_hint()
        self.base_url.setToolTip(rtl_tooltip(text("hint.url")))
        self.api_key.setToolTip(rtl_tooltip(text("hint.key")))
        self.model.setToolTip(rtl_tooltip(text("hint.model")))
        self.save_button.setText(text("button.save"))
        self.save_button.setToolTip(rtl_tooltip(text("tip.save")))
        self.apply_all_button.setText(text("button.apply_all"))
        self.apply_all_button.setToolTip(rtl_tooltip(text("tip.apply_all")))
        if not self._testing:
            self.test_button.setText(text("button.test"))
        self.test_button.setToolTip(rtl_tooltip(text("tip.test")))
        self._edit_button.setText(text("button.edit"))
        self._edit_button.setToolTip(rtl_tooltip(text("tip.edit")))
        for button, url in self._presets:
            button.setToolTip(rtl_tooltip(text("tip.preset", url=url)))
        line = self.model.lineEdit()
        if line is not None:
            refresh_direction(line)
        self._render_result(announce=False)
        if self._collapsed:
            set_rtl_label(self._summary, self._summary_text())

    def current_result(self) -> tuple[str, str]:
        """Return the visible result and its tone."""
        return self._result_plain, self._result_tone

    def clear_ephemeral_result(self) -> None:
        """Hide a success/ok result without re-announcing to the dock."""
        if self._testing or self._result_tone != "ok":
            return
        self._result_mode = "key"
        self._result_key = "connection.test_hint"
        self._result_values = {}
        self._paint_result(text("connection.test_hint"), "info")

    def _show_key(self, key: str, tone: str = "alert", **values: object) -> None:
        self._result_mode = "key"
        self._result_key = key
        self._result_values = values
        self._show(text(key, **values), tone, key)

    def _show_revalidate(self, message: str) -> None:
        self._result_mode = "revalidate"
        self._show(message, "alert", "")

    def _show(self, message: str, tone: str = "alert", key: str = "") -> None:
        self._paint_result(message, tone)
        self.reported.emit(message, tone, key)

    def _render_result(self, announce: bool) -> None:
        key = ""
        if self._testing and self._progress_key:
            message = self._with_elapsed(text(self._progress_key))
        elif self._result_mode == "tester":
            message = self._tester_message(self._result_plain)
        elif self._result_mode == "revalidate":
            message = validate_base_url(self.base_url.text()) or text(
                "connection.test_hint"
            )
        elif self._result_mode == "key":
            message = text(self._result_key, **self._result_values)
            key = self._result_key
        else:
            message = self._result_plain
        self._paint_result(message, self._result_tone)
        if announce:
            self.reported.emit(message, self._result_tone, key)

    def _tester_message(self, fallback: str) -> str:
        message = self._tester.last_message() or fallback
        if not self._trimmed:
            return message
        return text(
            "connection.trimmed",
            message=message,
            count=persian_digits(_MODEL_LIMIT),
        )

    def _paint_result(self, text: str, tone: str) -> None:
        self._result_plain = text
        self._result_tone = tone
        color = apply_status_color(self.result, tone)
        set_rtl_label(self.result, text, top=True, color=color)


def _initial_key(key_storage: str) -> tuple[str, str]:
    if key_storage == "settings":
        return "key.plain_notice", "alert"
    if key_storage == "auth_locked":
        return "key.locked", "alert"
    return "connection.test_hint", "info"


def _named_label() -> QLabel:
    label = QLabel()
    align_persian(label)
    return label
