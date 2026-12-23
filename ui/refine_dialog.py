"""Ask for a short revision before sending the current output back to the model."""

from __future__ import annotations

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..core.i18n import is_rtl, text
from .bidi import (
    apply_status_color,
    bind_direction,
    rtl_tooltip,
    set_message_label,
    set_rtl_label,
    ui_layout_direction,
)
from .buttons import style_button
from .prompt_edit import PromptEdit
from .typeface import apply_plugin_font


def ask_refine_instruction(parent: QWidget | None) -> str | None:
    """Return the revision text, or None when canceled. Empty text stays open."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(text("dialog.refine.title"))
    dialog.setLayoutDirection(ui_layout_direction())
    dialog.setMinimumWidth(420)
    dialog.resize(460, 260)
    apply_plugin_font(dialog)

    layout = QVBoxLayout(dialog)
    label = QLabel()
    set_rtl_label(label, text("dialog.refine.body"), top=True)
    label.setWordWrap(True)
    layout.addWidget(label)

    editor = PromptEdit(text("dialog.refine.hint"))
    editor.setMinimumHeight(84)
    bind_direction(
        editor,
        "rtl" if is_rtl() else "ltr",
        top=True,
        rtl_if_present=True,
    )
    layout.addWidget(editor, 1)

    warning = QLabel()
    warning.setWordWrap(True)
    warning.hide()
    layout.addWidget(warning)

    buttons = QHBoxLayout()
    buttons.addStretch(1)
    cancel = QPushButton(text("button.dismiss"))
    cancel.setAutoDefault(False)
    cancel.setCursor(Qt.CursorShape.PointingHandCursor)
    cancel.setToolTip(rtl_tooltip(text("button.dismiss")))
    send = QPushButton(text("button.refine"))
    send.setAutoDefault(True)
    send.setDefault(True)
    style_button(send, "refine")
    send.setToolTip(rtl_tooltip(text("tip.refine")))

    def show_need_text() -> None:
        color = apply_status_color(warning, "alert")
        set_message_label(warning, text("dialog.refine.need_text"), top=True, color=color)
        warning.show()
        editor.setFocus()

    def hide_need_text() -> None:
        if editor.toPlainText().strip():
            warning.hide()

    def submit() -> None:
        if not editor.toPlainText().strip():
            show_need_text()
            return
        dialog.accept()

    cancel.clicked.connect(dialog.reject)
    send.clicked.connect(submit)
    editor.textChanged.connect(hide_need_text)
    buttons.addWidget(cancel)
    buttons.addWidget(send)
    layout.addLayout(buttons)

    editor.setFocus()
    if dialog.exec() != QDialog.DialogCode.Accepted:
        return None
    instruction = editor.toPlainText().strip()
    return instruction or None
