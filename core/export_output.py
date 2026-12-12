"""Export assistant output to common file formats without extra packages."""

from __future__ import annotations

import html
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from .i18n import is_rtl, text
from .table_parse import parse_table, table_to_csv
from ..utils.text import contains_rtl_letter, iter_bidi_chunks

_FORMATS = ("txt", "html", "csv", "xlsx", "pdf")
_UI_FACE = "Vazirmatn"


def _face_css(*, size_px: int = 14) -> str:
    """Local UI face for HTML/PDF; falls back to common system sans fonts."""
    return (
        f"font-family: '{_UI_FACE}', 'Segoe UI', Tahoma, sans-serif;"
        f" font-size: {max(11, size_px)}px;"
    )


def export_formats() -> tuple[str, ...]:
    """Return supported export format ids."""
    return _FORMATS


def export_output(path: Path, payload: str, fmt: str) -> str:
    """Write ``payload`` to ``path`` in ``fmt``. Return empty string or error key."""
    data = payload if payload is not None else ""
    fmt = fmt.lower().strip()
    if fmt not in _FORMATS:
        return "export.unsupported"
    try:
        if fmt == "txt":
            path.write_text(data, encoding="utf-8")
        elif fmt == "html":
            path.write_text(html_document(data), encoding="utf-8")
        elif fmt == "csv":
            path.write_text(_csv_payload(data), encoding="utf-8-sig")
        elif fmt == "xlsx":
            _write_xlsx(path, data)
        elif fmt == "pdf":
            error = _write_pdf(path, data)
            if error:
                return error
    except OSError:
        return "export.write_failed"
    return ""


def html_document(payload: str) -> str:
    """Build a standalone HTML document for preview or save."""
    body = rich_body_html(payload)
    direction = "rtl" if is_rtl() or contains_rtl_letter(payload) else "ltr"
    align = "right" if direction == "rtl" else "left"
    title = html.escape(text("export.html_title"))
    face = _face_css(size_px=14)
    return (
        "<!DOCTYPE html>\n<html lang=\"fa\" dir=\""
        + direction
        + "\">\n<head>\n<meta charset=\"utf-8\"/>\n"
        f"<title>{title}</title>\n"
        "<style>\n"
        f"body{{{face} margin:24px; line-height:1.5;"
        f"direction:{direction};text-align:{align};}}\n"
        "table{border-collapse:collapse;width:100%;margin-top:12px;}\n"
        f"th,td{{border:1px solid #9aa7b5;padding:8px 10px;vertical-align:top;{face}}}\n"
        "th{background:#e8eef6;font-weight:700;}\n"
        "td.num,th.num{direction:ltr;text-align:left;font-variant-numeric:tabular-nums;}\n"
        "tr:nth-child(even) td{background:#f7f9fc;}\n"
        f"pre{{white-space:pre-wrap;{face}}}\n"
        "</style>\n</head>\n<body>\n"
        f"{body}\n</body>\n</html>\n"
    )


def rich_body_html(payload: str) -> str:
    """HTML fragment: table when possible, otherwise mixed bidi preformatted text."""
    rows = parse_table(payload)
    if rows:
        return _table_html(rows)
    return _pre_html(payload)


def _csv_payload(payload: str) -> str:
    rows = parse_table(payload)
    if rows:
        return table_to_csv(rows)
    return payload.replace("\r\n", "\n")


def _table_html(rows: list[list[str]]) -> str:
    header, *body = rows
    parts = ['<table dir="rtl">', "<thead><tr>"]
    for cell in header:
        cls = ' class="num"' if _looks_latin_value(cell) and not contains_rtl_letter(cell) else ""
        align = "left" if cls else "right"
        parts.append(
            f'<th{cls} style="text-align:{align}">{_cell_html(cell)}</th>'
        )
    parts.append("</tr></thead><tbody>")
    for row in body:
        parts.append("<tr>")
        for index, cell in enumerate(row):
            header_cell = header[index] if index < len(header) else ""
            numeric = _looks_latin_value(cell) or _looks_latin_value(header_cell)
            if contains_rtl_letter(cell):
                numeric = False
            cls = ' class="num"' if numeric else ""
            align = "left" if numeric else "right"
            parts.append(
                f'<td{cls} style="text-align:{align}">{_cell_html(cell)}</td>'
            )
        parts.append("</tr>")
    parts.append("</tbody></table>")
    return "".join(parts)


def _pre_html(payload: str) -> str:
    if not contains_rtl_letter(payload):
        safe = html.escape(payload)
        return f'<pre dir="ltr" style="text-align:left">{safe}</pre>'
    parts: list[str] = []
    for kind, chunk in iter_bidi_chunks(payload):
        safe = html.escape(chunk)
        if kind == "ltr":
            parts.append(f'<span dir="ltr">{safe}</span>')
        else:
            parts.append(safe)
    return f'<pre dir="rtl" style="text-align:right">{"".join(parts)}</pre>'


def _cell_html(cell: str) -> str:
    if not contains_rtl_letter(cell):
        return f'<span dir="ltr">{html.escape(cell)}</span>'
    parts: list[str] = []
    for kind, chunk in iter_bidi_chunks(cell):
        safe = html.escape(chunk)
        if kind == "ltr":
            parts.append(f'<span dir="ltr">{safe}</span>')
        else:
            parts.append(safe)
    return "".join(parts)


def _looks_latin_value(cell: str) -> bool:
    stripped = cell.strip()
    if not stripped:
        return False
    if contains_rtl_letter(stripped):
        return False
    return any(ch.isdigit() or ("A" <= ch <= "Z") or ("a" <= ch <= "z") for ch in stripped)


def _write_xlsx(path: Path, payload: str) -> None:
    rows = parse_table(payload) or [[line] for line in payload.splitlines()] or [[""]]
    sheet_rows = []
    for r_index, row in enumerate(rows, start=1):
        cells = []
        for c_index, value in enumerate(row, start=1):
            ref = f"{_col_name(c_index)}{r_index}"
            cells.append(
                f'<c r="{ref}" t="inlineStr"><is><t>'
                f"{xml_escape(value)}</t></is></c>"
            )
        sheet_rows.append(f"<row r=\"{r_index}\">{''.join(cells)}</row>")
    sheet = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"<sheetData>{''.join(sheet_rows)}</sheetData></worksheet>"
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets><sheet name="GeoAssistant" sheetId="1" r:id="rId1"/></sheets>'
        "</workbook>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        'Target="worksheets/sheet1.xml"/>'
        "</Relationships>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        "</Types>"
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        archive.writestr("xl/worksheets/sheet1.xml", sheet)


def _write_pdf(path: Path, payload: str) -> str:
    """Render HTML to PDF via Qt so Persian text stays readable."""
    try:
        from qgis.PyQt.QtGui import QTextDocument
        from qgis.PyQt.QtPrintSupport import QPrinter
    except ImportError:
        return "export.pdf_unavailable"
    from ..ui.typeface import ensure_vazirmatn, report_font

    ensure_vazirmatn()
    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(str(path))
    document = QTextDocument()
    document.setDefaultFont(report_font(11))
    document.setHtml(html_document(payload))
    document.print_(printer)
    return ""


def _col_name(index: int) -> str:
    name = ""
    while index:
        index, rem = divmod(index - 1, 26)
        name = chr(65 + rem) + name
    return name
