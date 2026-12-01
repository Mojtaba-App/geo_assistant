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

from .filter_history import FilterHistory

LOG_TAG = "Geo Assistant"
_FILTERS = FilterHistory()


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


def map_context(layer: QgsVectorLayer | None, *, include_active: bool = False) -> str:
    """Describe the project and one layer. Attribute values are never included."""
    if layer is None and include_active:
        active = iface.activeLayer() if iface is not None else None
        layer = active if isinstance(active, QgsVectorLayer) else None
    lines: list[str] = []
    project = QgsProject.instance()
    if project is not None:
        crs = project.crs()
        authid = ""
        if crs is not None and crs.isValid():
            authid = crs.authid()
        lines.append(f"Project CRS: {authid or 'unknown'}")
        lines.append(f"Map layers: {project.count()}")
    detail = layer_context(layer).strip()
    if detail:
        lines.append(detail)
    if isinstance(layer, QgsVectorLayer):
        lines.append(f"Selected features: {layer.selectedFeatureCount()}")
    return "\n".join(lines)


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
    previous = layer.subsetString()
    if not text:
        if layer.setSubsetString(""):
            _FILTERS.remember(layer.id(), previous)
            return True, "فیلتر لایه برداشته شد."
        return False, "برداشتن فیلتر ممکن نشد."
    parsed = QgsExpression(text)
    if parsed.hasParserError():
        detail = parsed.parserErrorString().strip()
        extra = f" {detail}" if detail else ""
        return False, f"عبارت نامعتبر است.{extra}"
    if not layer.setSubsetString(text):
        return False, "لایه این فیلتر را نپذیرفت."
    _FILTERS.remember(layer.id(), previous)
    return True, "فیلتر روی لایه اعمال شد."


def restore_previous_subset(layer: QgsVectorLayer | None) -> tuple[bool, str]:
    """Put back the subset stored before the latest change on this layer."""
    if not isinstance(layer, QgsVectorLayer):
        return False, "یک لایهٔ برداری انتخاب کنید."
    previous = _FILTERS.undo(layer.id())
    if previous is None:
        return False, "فیلتر قبلی برای این لایه ذخیره نشده است."
    if layer.setSubsetString(previous):
        return True, "فیلتر قبلی برگردانده شد."
    _FILTERS.remember(layer.id(), previous)
    return False, "برگرداندن فیلتر ممکن نشد."
