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

from .filter_expr import looks_like_field_calculator
from .filter_history import FilterHistory
from .i18n import text

LOG_TAG = "Geo Assistant"
_FILTERS = FilterHistory()


def run_console_code(source: str) -> tuple[bool, str]:
    """Execute console code. Returns success and stdout or a traceback."""
    namespace = {"iface": iface, "QgsProject": QgsProject}
    buffer = io.StringIO()
    try:
        with redirect_stdout(buffer):
            # The Run button is the console: the user confirmed this source.
            exec(  # nosec B102
                compile(source, "<geo_assistant>", "exec"),
                namespace,
                namespace,
            )  # noqa: S102
    except Exception as exc:  # noqa: BLE001
        QgsMessageLog.logMessage(
            text("log.run_failed", name=type(exc).__name__),
            LOG_TAG,
            Qgis.MessageLevel.Warning,
        )
        return False, traceback.format_exc()
    printed = buffer.getvalue().strip()
    if printed:
        return True, printed
    return True, text("run.silent")


def active_vector_layer() -> QgsVectorLayer | None:
    """Return the active map layer when it is a vector layer."""
    if iface is None:
        return None
    layer = iface.activeLayer()
    return layer if isinstance(layer, QgsVectorLayer) else None


def map_context(layer: QgsVectorLayer | None, *, include_active: bool = False) -> str:
    """Describe the project and one layer. Attribute values are never included."""
    if layer is None and include_active:
        layer = active_vector_layer()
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
    """Validate text and store it as the provider subset string.

    Field Calculator expressions are rejected up front. Layer filters use
    provider SQL (for example OGR), not full QgsExpression geometry helpers.
    """
    if not isinstance(layer, QgsVectorLayer):
        return False, text("filter.need_layer")
    source = expression.strip()
    previous = layer.subsetString()
    if not source:
        if layer.setSubsetString(""):
            _FILTERS.remember(layer.id(), previous)
            return True, text("filter.cleared")
        return False, text("filter.clear_failed")
    if looks_like_field_calculator(source):
        return False, text("filter.not_subset")
    parsed = QgsExpression(source)
    if parsed.hasParserError():
        detail = parsed.parserErrorString().strip()
        extra = f" {detail}" if detail else ""
        return False, text("filter.invalid", detail=extra)
    if not layer.setSubsetString(source):
        # Provider rejected it; often still a calculator-style expression.
        if looks_like_field_calculator(source):
            return False, text("filter.not_subset")
        return False, text("filter.rejected")
    _FILTERS.remember(layer.id(), previous)
    return True, text("filter.applied")


def restore_previous_subset(layer: QgsVectorLayer | None) -> tuple[bool, str]:
    """Put back the subset stored before the latest change on this layer."""
    if not isinstance(layer, QgsVectorLayer):
        return False, text("filter.need_layer")
    previous = _FILTERS.undo(layer.id())
    if previous is None:
        return False, text("filter.none")
    if layer.setSubsetString(previous):
        return True, text("filter.restored")
    _FILTERS.remember(layer.id(), previous)
    return False, text("filter.restore_failed")
