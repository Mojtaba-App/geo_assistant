"""Confirm a code run and show a large, copyable result."""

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

from ..core.export_output import rich_body_html
from ..core.i18n import text
from ..utils.text import contains_rtl_letter
from .bidi import (
    apply_status_color,
    message_label_qss,
    set_message_label,
    set_rtl_label,
    ui_layout_direction,
)
from .buttons import style_button
from .export_bar import ExportBar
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
    dialog.resize(640, 480)
    dialog.setMinimumSize(460, 320)
    apply_plugin_font(dialog)

    layout = QVBoxLayout(dialog)
    summary = QLabel()
    summary.setWordWrap(True)
    tone = "ok" if ok else "alert"
    color = apply_status_color(summary, tone)
    set_rtl_label(
        summary,
        text("dialog.result.ok" if ok else "dialog.result.failed"),
        top=True,
        color=color,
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
    output.setHtml(_report_document(report))
    output.setMinimumHeight(240)
    layout.addWidget(output, 1)

    note = QLabel()
    note.setWordWrap(True)
    layout.addWidget(note)

    export = ExportBar()
    export.set_payload(report)

    def on_export(key: str, export_tone: str) -> None:
        export_color = apply_status_color(note, export_tone)
        set_message_label(note, text(key), top=True, color=export_color)

    export.reported.connect(on_export)
    layout.addWidget(export)

    buttons = QHBoxLayout()
    copy_button = QPushButton(text("dialog.result.copy"))
    copy_button.setAutoDefault(False)
    style_button(copy_button, "copy")

    def copy_output() -> None:
        QApplication.clipboard().setText(report)
        color_ok = apply_status_color(note, "ok")
        set_message_label(note, text("dialog.result.copied"), top=True, color=color_ok)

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


def _report_document(report: str) -> str:
    """Full HTML document fragment for the run result viewer."""
    body = rich_body_html(report)
    return (
        "<html><head><style>"
        "body{margin:8px;font-family:Consolas,'Courier New',monospace;font-size:12px;}"
        "table{border-collapse:collapse;width:100%;}"
        "th,td{border:1px solid #8a97a8;padding:7px 9px;vertical-align:top;}"
        "th{background:#e7eef8;font-weight:700;}"
        "td.num,th.num{direction:ltr;text-align:left;"
        "font-variant-numeric:tabular-nums;}"
        "tr:nth-child(even) td{background:#f5f8fc;}"
        "pre{white-space:pre-wrap;margin:0;}"
        "</style></head><body>"
        f"{body}</body></html>"
    )
