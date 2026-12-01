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

LOG_TAG = "Geo Assistant"

_PROVIDER_RANK = {"native": 0, "qgis": 1, "gdal": 2, "3d": 3, "grass": 4}


def algorithm_catalog(prompt: str) -> str:
    """Return installed toolbox lines that match the request."""
    lines = [
        f"{algorithm.id()} | {algorithm.displayName()}"
        for algorithm in sorted(_visible_algorithms(), key=_sort_key)
    ]
    return "\n".join(rank_catalog(lines, prompt))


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
        return False, "این ابزار در جعبه‌ابزار Processing نصب نیست یا قابل پیشنهاد نیست."
    try:
        from qgis import processing
    except ImportError:
        return False, "افزونهٔ Processing بارگذاری نشده است."
    try:
        processing.execAlgorithmDialog(algorithm_id, {})
    except QgsNotSupportedException:
        return False, "افزونهٔ Processing بارگذاری نشده است."
    except Exception as exc:  # noqa: BLE001
        QgsMessageLog.logMessage(
            f"باز کردن ابزار ناموفق بود: {type(exc).__name__}",
            LOG_TAG,
            Qgis.MessageLevel.Warning,
        )
        return False, "پنجرهٔ ابزار باز نشد."
    return (
        True,
        "پنجرهٔ ابزار بسته شد. اجرا فقط اگر خودتان در آن پنجره تأیید کرده باشید انجام شده است.",
    )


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
    flags = algorithm.flags()
    hidden = (
        Qgis.ProcessingAlgorithmFlag.HideFromToolbox,
        Qgis.ProcessingAlgorithmFlag.SecurityRisk,
        Qgis.ProcessingAlgorithmFlag.Deprecated,
    )
    return any(bool(flags & flag) for flag in hidden)


def _sort_key(algorithm: QgsProcessingAlgorithm) -> tuple[int, str]:
    algorithm_id = algorithm.id()
    provider = algorithm_id.split(":", 1)[0]
    return (_PROVIDER_RANK.get(provider, 9), algorithm_id)
