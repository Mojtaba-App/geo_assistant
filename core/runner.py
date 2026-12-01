"""Run reviewed PyQGIS on the QGIS main thread and apply an expression filter."""

import io
import traceback
from contextlib import redirect_stdout

from qgis.core import (
    Qgis,
    QgsExpression,
    QgsMessageLog,
    QgsProject,
    QgsVectorLayer,
    QgsWkbTypes,
)
from qgis.utils import iface

LOG_TAG = "Geo Assistant"


def run_console_code(source: str) -> tuple[bool, str]:
    """Execute console code. Returns success and stdout or a traceback."""
    namespace = {"iface": iface, "QgsProject": QgsProject}
    buffer = io.StringIO()
    try:
        with redirect_stdout(buffer):
            # The Run button is the console: the user confirmed this source.
            exec(compile(source, "<geo_assistant>", "exec"), namespace, namespace)  # noqa: S102
    except Exception as exc:  # noqa: BLE001
        QgsMessageLog.logMessage(
            f"اجرای کد ناموفق بود: {type(exc).__name__}",
            LOG_TAG,
            Qgis.MessageLevel.Warning,
        )
        return False, traceback.format_exc()
    printed = buffer.getvalue().strip()
    if printed:
        return True, printed
    return True, "کد بدون خروجی چاپ‌شده اجرا شد."


def layer_context(layer: QgsVectorLayer | None) -> str:
    """Describe a vector layer without copying attribute values."""
    if not isinstance(layer, QgsVectorLayer):
        return ""
    names = [f"{field.name()} ({field.typeName()})" for field in layer.fields()]
    geometry = QgsWkbTypes.displayString(layer.wkbType())
    fields = ", ".join(names) if names else "none"
    return f"\n\nLayer: {layer.name()}\nGeometry: {geometry}\nFields: {fields}"


def apply_subset(layer: QgsVectorLayer | None, expression: str) -> tuple[bool, str]:
    """Validate a QGIS expression and store it as the layer subset."""
    if not isinstance(layer, QgsVectorLayer):
        return False, "یک لایهٔ برداری انتخاب کنید."
    text = expression.strip()
    if not text:
        if layer.setSubsetString(""):
            return True, "فیلتر لایه برداشته شد."
        return False, "برداشتن فیلتر ممکن نشد."
    parsed = QgsExpression(text)
    if parsed.hasParserError():
        detail = parsed.parserErrorString().strip()
        extra = f" {detail}" if detail else ""
        return False, f"عبارت نامعتبر است.{extra}"
    if not layer.setSubsetString(text):
        return False, "لایه این فیلتر را نپذیرفت."
    return True, "فیلتر روی لایه اعمال شد."
