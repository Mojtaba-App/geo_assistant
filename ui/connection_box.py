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

from ..core.connection_test import ConnectionTester
from ..core.notices import persian_digits
from ..core.presets import LOCAL_PRESETS
from ..core.profiles import ProfileDraft, load_profile, save_profile
from ..core.urls import normalize_base_url, validate_base_url
from .bidi import (
    align_persian,
    apply_status_color,
    apply_widget_direction,
    bind_direction,
    force_ltr,
    rtl_tooltip,
    set_rtl_label,
)
from .busy_bar import BusyBar
from .buttons import restyle_buttons, style_button

_MODEL_LIMIT = 400


class ConnectionBox(QGroupBox):
    """Edit and test the model connection that belongs to one tab."""

    reported = pyqtSignal(str, str)

    def __init__(
        self, profile_id: str, title: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(title, parent)
        self.profile_id = profile_id
        self._testing = False
        self._progress_label = ""
        self._result_plain = ""
        self._result_tone = "plain"
        self._collapsed = False
        self.setObjectName(f"connectionBox_{profile_id}")
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setAlignment(Qt.AlignmentFlag.AlignRight)

        profile = load_profile(profile_id)
        self.base_url = QLineEdit()
        self.base_url.setObjectName(f"baseUrl_{profile_id}")
        self.base_url.setText(profile.base_url)
        self.base_url.setPlaceholderText("https://api.openai.com/v1")
        self.base_url.setToolTip(
            rtl_tooltip("نشانی سرویس سازگار با OpenAI، معمولاً تا /v1")
        )
        force_ltr(self.base_url)

        self.api_key = QgsPasswordLineEdit()
        self.api_key.setObjectName(f"apiKey_{profile_id}")
        self.api_key.setText(profile.api_key)
        self.api_key.setToolTip(
            rtl_tooltip("برای Ollama و LM Studio روی localhost خالی بماند")
        )
        force_ltr(self.api_key)

        self.model = QComboBox()
        self.model.setObjectName(f"model_{profile_id}")
        self.model.setEditable(True)
        self.model.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.model.setEditText(profile.model)
        self.model.setToolTip(
            rtl_tooltip(
                "پس از تست موفق، فهرست مدل‌ها پر می‌شود. نام را هم می‌توانید بنویسید."
            )
        )
        self.model.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        line = self.model.lineEdit()
        if line is not None:
            line.setPlaceholderText("gpt-4o")
            force_ltr(line)
            bind_direction(line, "ltr")

        self.hint = QLabel(
            "برای سرور محلی کلید می‌تواند خالی باشد. نشانی سرورهای دیگر باید https باشد."
        )
        self.hint.setWordWrap(True)
        set_rtl_label(self.hint, self.hint.text(), top=True)

        self.save_button = QPushButton("ذخیره")
        self.save_button.setObjectName(f"saveConnection_{profile_id}")
        self.save_button.setAutoDefault(False)
        self.save_button.setToolTip(
            rtl_tooltip("نشانی، کلید و نام مدل همین تب ذخیره می‌شود")
        )
        self.save_button.clicked.connect(self.save)
        style_button(self.save_button, "save")

        self.test_button = QPushButton("تست اتصال")
        self.test_button.setObjectName(f"testConnection_{profile_id}")
        self.test_button.setAutoDefault(False)
        self.test_button.setToolTip(
            rtl_tooltip("درخواست به مسیر models فرستاده می‌شود و کدی اجرا نمی‌شود")
        )
        self.test_button.clicked.connect(self.toggle_test)
        style_button(self.test_button, "test")

        self.result = QLabel()
        self.result.setObjectName(f"connectionResult_{profile_id}")
        self.result.setWordWrap(True)
        self.result.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self._paint_result(*self._initial_result(profile.key_storage))

        self._summary = QLabel()
        self._summary.setWordWrap(True)
        self._edit_button = QPushButton("ویرایش اتصال")
        self._edit_button.setAutoDefault(False)
        self._edit_button.setToolTip(
            rtl_tooltip("نشانی، کلید و مدل دوباره نشان داده می‌شود")
        )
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
            button.setToolTip(
                rtl_tooltip(
                    f"نشانی {url} در فرم گذاشته می‌شود. کلید ذخیره‌شده تا دکمهٔ ذخیره پاک نمی‌شود."
                )
            )
            button.clicked.connect(
                lambda _checked=False, preset=url: self._apply_preset(preset)
            )
            preset_row.addWidget(button)
        preset_row.addStretch(1)

        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        form.setLabelAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )
        form.addRow(_persian_label("نشانی پایه:"), self.base_url)
        form.addRow(_persian_label("کلید API:"), self.api_key)
        form.addRow(_persian_label("نام مدل:"), self.model)

        buttons = QHBoxLayout()
        buttons.addWidget(self.test_button)
        buttons.addWidget(self.save_button)
        buttons.addStretch(1)

        self._details = QWidget()
        details = QVBoxLayout(self._details)
        details.setContentsMargins(0, 0, 0, 0)
        details.addLayout(preset_row)
        details.addLayout(form)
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
        self._set_collapsed(bool(profile.base_url.strip() and profile.model.strip()))

    def save(self) -> None:
        """Validate and store this tab's connection."""
        url = normalize_base_url(self.base_url.text())
        self.base_url.setText(url)
        if url:
            error = validate_base_url(url)
            if error:
                self._set_collapsed(False)
                self._show(error, "alert")
                return
        model = self.model.currentText().strip()
        self.model.setEditText(model)
        warning = save_profile(
            ProfileDraft(self.profile_id, url, model, self.api_key.text().strip()),
            self,
        )
        if warning:
            self._show(warning, "alert")
            return
        self._show("اتصال این تب ذخیره شد.", "ok")
        if url and model:
            self._set_collapsed(True)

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
            self._show(error, "alert")
            return
        self._set_collapsed(False)
        self._set_busy(True)
        self._progress_label = "در حال اتصال…"
        self._show(self._progress_label, "plain")
        self._tester.start(url, self.api_key.text().strip())

    def abort(self) -> None:
        """Cancel the running test and return the form to idle."""
        was_running = self._testing
        self._tester.abort()
        if was_running:
            self._set_busy(False)
            self._show("آزمایش اتصال لغو شد.", "plain")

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
        text = message
        if len(ids) > _MODEL_LIMIT:
            text = f"{message} {_MODEL_LIMIT} مدل اول در فهرست گذاشته شد."
        self._show(text, "ok" if ok else "alert")
        if ok and self.model.currentText().strip():
            self._set_collapsed(True)
        elif not ok:
            self._set_collapsed(False)

    def _on_progress(self, ratio: float, label: str) -> None:
        self.progress.set_ratio(ratio)
        if label and label != self._progress_label:
            self._progress_label = label
            self._show(self._with_elapsed(label), "plain")

    def _set_busy(self, busy: bool) -> None:
        self._testing = busy
        self.test_button.setText("لغو" if busy else "تست اتصال")
        style_button(self.test_button, "cancel" if busy else "test")
        for widget in (self.base_url, self.api_key, self.model, self.save_button):
            widget.setEnabled(not busy)
        if busy:
            self._progress_label = "در حال اتصال…"
            self.progress.start()
        else:
            self.progress.stop()

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange:
            self._paint_result(self._result_plain, self._result_tone)
            restyle_buttons(self)

    def _apply_preset(self, url: str) -> None:
        self._set_collapsed(False)
        self.base_url.setText(url)
        self._show(
            "نشانی محلی در فرم گذاشته شد. کلید ذخیره‌شده تا دکمهٔ ذخیره عوض نمی‌شود.",
            "plain",
        )

    def _on_elapsed(self, _seconds: int) -> None:
        if self._testing and self._progress_label:
            self._show(self._with_elapsed(self._progress_label), "plain")

    def _with_elapsed(self, label: str) -> str:
        seconds = self.progress.elapsed()
        if seconds <= 0:
            return label
        return f"{label} ({persian_digits(seconds)} ثانیه)"

    def _set_collapsed(self, collapsed: bool) -> None:
        if self._testing:
            collapsed = False
        self._collapsed = collapsed
        self._details.setVisible(not collapsed)
        self._summary_wrap.setVisible(collapsed)
        if collapsed:
            set_rtl_label(self._summary, self._summary_text())

    def _summary_text(self) -> str:
        host = urlparse(self.base_url.text().strip()).hostname or "بدون میزبان"
        model = self.model.currentText().strip() or "بدون مدل"
        return f"{model} روی {host}"

    def _show(self, text: str, tone: str = "alert") -> None:
        self._paint_result(text, tone)
        self.reported.emit(text, tone)

    def _paint_result(self, text: str, tone: str) -> None:
        self._result_plain = text
        self._result_tone = tone
        color = apply_status_color(self.result, tone)
        set_rtl_label(self.result, text, top=True, color=color)

    def _initial_result(self, key_storage: str) -> tuple[str, str]:
        if key_storage == "settings":
            return "کلید بدون رمزنگاری در تنظیمات QGIS ذخیره شده است.", "alert"
        if key_storage == "auth_locked":
            return "کلید رمزنگاری شده، اما رمز اصلی QGIS تأیید نشد.", "alert"
        return "برای آزمایش، تست اتصال را بزنید.", "plain"


def _persian_label(text: str) -> QLabel:
    label = QLabel(text)
    align_persian(label)
    return label
