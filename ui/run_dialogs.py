"""Confirm a code run and show a large, copyable result."""

import html

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..core.i18n import text
from ..utils.text import contains_rtl_letter, iter_bidi_chunks
from .bidi import (
    message_label_qss,
    set_message_label,
    set_rtl_label,
    ui_layout_direction,
)
from .buttons import style_button
from .typeface import apply_plugin_font, monospace_font


def confirm_run(parent: QWidget | None, warnings: list[str]) -> bool:
    """Ask before code runs. Returns True only when the user accepts."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Warning if warnings else QMessageBox.Icon.Question)
    box.setWindowTitle(text("dialog.run.title"))
    box.setLayoutDirection(ui_layout_direction())
    box.setTextFormat(Qt.TextFormat.PlainText)
    apply_plugin_font(box)
    box.setStyleSheet(message_label_qss(box))
    lines = [
        text("dialog.run.body"),
        "",
        text("dialog.run.risks"),
        f"• {text('dialog.run.risk_copy')}",
        f"• {text('dialog.run.risk_scan')}",
        f"• {text('dialog.run.risk_cancel')}",
    ]
    if warnings:
        lines.append("")
        lines.append(text("dialog.run.warnings"))
        lines.extend(f"• {item}" for item in warnings)
    box.setText("\n".join(lines))
    accept = box.addButton(text("dialog.run.accept"), QMessageBox.ButtonRole.AcceptRole)
    box.addButton(text("button.dismiss"), QMessageBox.ButtonRole.RejectRole)
    box.exec()
    return box.clickedButton() is accept


def show_run_report(parent: QWidget | None, ok: bool, report: str) -> None:
    """Show the run result in a large copyable box with correct bidi."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(text("dialog.result.title"))
    dialog.setLayoutDirection(ui_layout_direction())
    dialog.resize(560, 420)
    dialog.setMinimumSize(420, 280)
    apply_plugin_font(dialog)

    layout = QVBoxLayout(dialog)
    summary = QLabel()
    summary.setWordWrap(True)
    set_rtl_label(
        summary,
        text("dialog.result.ok" if ok else "dialog.result.failed"),
        top=True,
    )
    layout.addWidget(summary)

    output_label = QLabel()
    set_rtl_label(output_label, text("dialog.result.output"))
    layout.addWidget(output_label)

    output = QTextEdit()
    output.setReadOnly(True)
    output.setAcceptRichText(True)
    output.setFont(monospace_font())
    mixed = contains_rtl_letter(report)
    if mixed:
        output.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    else:
        output.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
    output.setHtml(_report_html(report, mixed=mixed))
    output.setMinimumHeight(220)
    layout.addWidget(output, 1)

    note = QLabel()
    note.setWordWrap(True)
    layout.addWidget(note)

    buttons = QHBoxLayout()
    copy_button = QPushButton(text("dialog.result.copy"))
    copy_button.setAutoDefault(False)
    style_button(copy_button, "copy")

    def copy_output() -> None:
        QApplication.clipboard().setText(report)
        set_message_label(note, text("dialog.result.copied"), color="#0b6b3a")

    copy_button.clicked.connect(copy_output)
    buttons.addWidget(copy_button)
    buttons.addStretch(1)
    close_button = QPushButton(text("dialog.result.close"))
    close_button.setAutoDefault(True)
    close_button.setDefault(True)
    close_button.clicked.connect(dialog.accept)
    buttons.addWidget(close_button)
    layout.addLayout(buttons)
    dialog.exec()


def _report_html(report: str, *, mixed: bool) -> str:
    mono = (
        "font-family: Consolas, 'Courier New', monospace;"
        " white-space: pre-wrap;"
        " font-size: 12px;"
    )
    if not mixed:
        safe = html.escape(report).replace("\n", "<br/>")
        return f'<div dir="ltr" align="left" style="{mono}">{safe}</div>'
    parts: list[str] = []
    for kind, chunk in iter_bidi_chunks(report):
        safe = html.escape(chunk).replace("\n", "<br/>")
        if kind == "ltr":
            parts.append(f'<span dir="ltr">{safe}</span>')
        else:
            parts.append(safe)
    return f'<div dir="rtl" align="right" style="{mono}">{"".join(parts)}</div>'
