"""List installed Processing algorithms and open one official dialog.

Nothing here calls ``processing.run``. A dialog opens only for an id that is
visible in the toolbox and is not marked as a security risk or deprecated.
"""

from qgis.core import (
    Qgis,
    QgsApplication,
    QgsMessageLog,
    QgsNotSupportedException,
    QgsProcessingAlgorithm,
)

from .catalog_rank import rank_catalog
from .i18n import text

LOG_TAG = "Geo Assistant"

_PROVIDER_RANK = {"native": 0, "qgis": 1, "gdal": 2, "3d": 3, "grass": 4}
_LINE_CACHE: list[str] | None = None
_LINE_CACHE_TOKEN: tuple[int, int] | None = None


def algorithm_catalog(prompt: str) -> str:
    """Return installed toolbox lines that match the request."""
    return "\n".join(rank_catalog(_catalog_lines(), prompt))


def clear_catalog_cache() -> None:
    """Drop the cached toolbox listing (tests / provider reload)."""
    global _LINE_CACHE, _LINE_CACHE_TOKEN
    _LINE_CACHE = None
    _LINE_CACHE_TOKEN = None


def _catalog_lines() -> list[str]:
    """Cache full toolbox lines; refresh when algorithm count or registry id changes."""
    global _LINE_CACHE, _LINE_CACHE_TOKEN
    registry = QgsApplication.processingRegistry()
    if registry is None:
        clear_catalog_cache()
        return []
    algorithms = list(registry.algorithms())
    token = (id(registry), len(algorithms))
    if _LINE_CACHE is not None and _LINE_CACHE_TOKEN == token:
        return _LINE_CACHE
    visible = [
        algorithm
        for algorithm in algorithms
        if algorithm is not None and not _blocked(algorithm)
    ]
    lines = [
        f"{algorithm.id()} | {algorithm.displayName()}"
        for algorithm in sorted(visible, key=_sort_key)
    ]
    _LINE_CACHE = lines
    _LINE_CACHE_TOKEN = token
    return lines


def algorithm_label(algorithm_id: str) -> str:
    """Return the toolbox title for an id that may be opened."""
    registry = QgsApplication.processingRegistry()
    if registry is None:
        return ""
    algorithm = registry.algorithmById(algorithm_id)
    if algorithm is None or _blocked(algorithm):
        return ""
    return algorithm.displayName().strip()


def accept_installed(
    steps: list[tuple[str, str]],
) -> tuple[list[tuple[str, str]], list[str]]:
    """Split steps into ones that may be opened and ids this QGIS does not offer."""
    accepted: list[tuple[str, str]] = []
    rejected: list[str] = []
    for algorithm_id, reason in steps:
        if _can_open(algorithm_id):
            accepted.append((algorithm_id, reason))
        else:
            rejected.append(algorithm_id)
    return accepted, rejected


def open_algorithm_dialog(algorithm_id: str) -> tuple[bool, str]:
    """Open the official Processing dialog. The algorithm is not run here."""
    if not _can_open(algorithm_id):
        return False, text("tool.unavailable")
    try:
        from qgis import processing
    except ImportError:
        return False, text("tool.not_loaded")
    try:
        processing.execAlgorithmDialog(algorithm_id, {})
    except QgsNotSupportedException:
        return False, text("tool.not_loaded")
    except Exception as exc:  # noqa: BLE001
        QgsMessageLog.logMessage(
            text("log.tool_failed", name=type(exc).__name__),
            LOG_TAG,
            Qgis.MessageLevel.Warning,
        )
        return False, text("tool.dialog_failed")
    return True, text("tool.dialog_closed")


def _visible_algorithms() -> list[QgsProcessingAlgorithm]:
    registry = QgsApplication.processingRegistry()
    if registry is None:
        return []
    visible: list[QgsProcessingAlgorithm] = []
    for algorithm in registry.algorithms():
        if algorithm is not None and not _blocked(algorithm):
            visible.append(algorithm)
    return visible


def _can_open(algorithm_id: str) -> bool:
    registry = QgsApplication.processingRegistry()
    if registry is None:
        return False
    algorithm = registry.algorithmById(algorithm_id)
    return algorithm is not None and not _blocked(algorithm)


def _blocked(algorithm: QgsProcessingAlgorithm) -> bool:
    """Hide toolbox-hidden, security-risk, and deprecated tools when those flags exist."""
    flags = algorithm.flags()
    enum = getattr(Qgis, "ProcessingAlgorithmFlag", None)
    if enum is None:
        return False
    for name in ("HideFromToolbox", "SecurityRisk", "Deprecated"):
        flag = getattr(enum, name, None)
        if flag is not None and bool(flags & flag):
            return True
    return False


def _sort_key(algorithm: QgsProcessingAlgorithm) -> tuple[int, str]:
    algorithm_id = algorithm.id()
    provider = algorithm_id.split(":", 1)[0]
    return (_PROVIDER_RANK.get(provider, 9), algorithm_id)
