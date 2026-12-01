"""Connection form for one tab: its own URL, key, model, and test button."""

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
from ..core.profiles import ProfileDraft, load_profile, save_profile
from ..core.urls import normalize_base_url, validate_base_url
from .bidi import (
    align_persian,
    apply_message_color,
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

    reported = pyqtSignal(str)

    def __init__(
        self, profile_id: str, title: str, parent: QWidget | None = None
    ) -> None:
        super().__init__(title, parent)
        self.profile_id = profile_id
        self._testing = False
        self._progress_label = ""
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

        self.result = QLabel(self._initial_message(profile.key_storage))
        self.result.setObjectName(f"connectionResult_{profile_id}")
        self.result.setWordWrap(True)
        self.result.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        set_rtl_label(self.result, self.result.text(), top=True)
        apply_message_color(self.result)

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

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.hint)
        self.progress = BusyBar()
        layout.addLayout(buttons)
        layout.addWidget(self.progress)
        layout.addWidget(self.result)

        self._tester = ConnectionTester(self)
        self._tester.finished.connect(self._on_test_finished)
        self._tester.progressed.connect(self._on_progress)

    def save(self) -> None:
        """Validate and store this tab's connection."""
        url = normalize_base_url(self.base_url.text())
        self.base_url.setText(url)
        if url:
            error = validate_base_url(url)
            if error:
                self._show(error)
                return
        model = self.model.currentText().strip()
        self.model.setEditText(model)
        warning = save_profile(
            ProfileDraft(self.profile_id, url, model, self.api_key.text().strip()),
            self,
        )
        self._show(warning or "اتصال این تب ذخیره شد.")

    def toggle_test(self) -> None:
        """Start a test, or cancel the one that is already running."""
        if self._testing:
            self.abort()
            return
        url = normalize_base_url(self.base_url.text())
        self.base_url.setText(url)
        error = validate_base_url(url)
        if error:
            self._show(error)
            return
        self._set_busy(True)
        self._show("در حال اتصال…")
        self._tester.start(url, self.api_key.text().strip())

    def abort(self) -> None:
        """Cancel the running test and return the form to idle."""
        was_running = self._testing
        self._tester.abort()
        if was_running:
            self._set_busy(False)
            self._show("آزمایش اتصال لغو شد.")

    def _on_test_finished(self, _ok: bool, message: str, model_ids: object) -> None:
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
        self._show(text)

    def _on_progress(self, ratio: float, label: str) -> None:
        self.progress.set_ratio(ratio)
        if label and label != self._progress_label:
            self._progress_label = label
            self._show(label)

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
            apply_message_color(self.result)
            restyle_buttons(self)

    def _show(self, text: str) -> None:
        set_rtl_label(self.result, text, top=True)
        apply_message_color(self.result)
        self.reported.emit(text)

    def _initial_message(self, key_storage: str) -> str:
        if key_storage == "settings":
            return "کلید بدون رمزنگاری در تنظیمات QGIS ذخیره شده است."
        if key_storage == "auth_locked":
            return "کلید رمزنگاری شده، اما رمز اصلی QGIS تأیید نشد."
        return "برای آزمایش، تست اتصال را بزنید."


def _persian_label(text: str) -> QLabel:
    label = QLabel(text)
    align_persian(label)
    return label
