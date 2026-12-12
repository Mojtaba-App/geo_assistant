"""Local Vazirmatn registration for plugin UI text.

Loads only the bundled TTF files under ``fonts/vazirmatn``. Code panels keep
the system fixed font; run-result views use Vazirmatn for Persian and English.
No network access.
"""

from __future__ import annotations

from pathlib import Path

from qgis.PyQt.QtGui import QFont, QFontDatabase
from qgis.PyQt.QtWidgets import QWidget

FAMILY = "Vazirmatn"
_FONT_DIR = Path(__file__).resolve().parents[1] / "fonts" / "vazirmatn"
_FILES = (
    "Vazirmatn-Regular.ttf",
    "Vazirmatn-Medium.ttf",
    "Vazirmatn-SemiBold.ttf",
    "Vazirmatn-Bold.ttf",
)
_loaded: bool | None = None


def font_dir() -> Path:
    """Directory that holds the bundled Vazirmatn files."""
    return _FONT_DIR


def bundled_font_files() -> list[Path]:
    """Return existing TTF paths that the plugin ships."""
    return [path for name in _FILES if (path := _FONT_DIR / name).is_file()]


def ensure_vazirmatn() -> bool:
    """Register bundled faces once. Returns True when at least one file loaded."""
    global _loaded
    if _loaded is not None:
        return _loaded
    ok = False
    for path in bundled_font_files():
        if QFontDatabase.addApplicationFont(str(path)) != -1:
            ok = True
    _loaded = ok
    return ok


def ui_font(
    point_size: int | None = None,
    *,
    weight: QFont.Weight = QFont.Weight.Normal,
) -> QFont:
    """UI font: Vazirmatn when available, otherwise the default sans-serif."""
    font = QFont()
    if ensure_vazirmatn():
        font.setFamily(FAMILY)
    else:
        font.setStyleHint(QFont.StyleHint.SansSerif)
    if point_size is not None and point_size > 0:
        font.setPointSize(point_size)
    font.setWeight(weight)
    return font


def heading_font(base_point_size: int | None = None) -> QFont:
    """Slightly larger SemiBold face for the dock title."""
    size = (base_point_size or QFont().pointSize() or 10) + 2
    return ui_font(size, weight=QFont.Weight.DemiBold)


def monospace_font() -> QFont:
    """Keep Code-tab editors on the system fixed font."""
    return QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)


def report_font(point_size: int | None = None) -> QFont:
    """Run-result viewer font: bundled Vazirmatn for FA and EN text."""
    size = point_size if point_size and point_size > 0 else 11
    return ui_font(size)


def font_css(extra: str = "") -> str:
    """CSS fragment for stylesheets so Qt does not fall back to the app font."""
    ensure_vazirmatn()
    bits = [f"font-family: '{FAMILY}', 'Vazirmatn Medium', sans-serif;"]
    if extra.strip():
        bits.append(extra.strip().rstrip(";"))
    return " ".join(bits)


def report_font_css(*, size_px: int = 13) -> str:
    """CSS font stack for run-result HTML / PDF (local family only)."""
    ensure_vazirmatn()
    return (
        f"font-family: '{FAMILY}', 'Segoe UI', Tahoma, sans-serif;"
        f" font-size: {max(11, size_px)}px;"
    )


def apply_plugin_font(widget: QWidget) -> None:
    """Apply Vazirmatn to a widget tree.

    Qt stylesheets without ``font-family`` ignore ``setFont`` and keep the
    application face, so the root also gets an explicit family rule.
    """
    if not ensure_vazirmatn():
        return
    current = widget.font()
    current.setFamily(FAMILY)
    widget.setFont(current)
    existing = widget.styleSheet().strip()
    rule = f"QWidget {{ {font_css()} }}"
    if "font-family:" in existing and FAMILY in existing:
        return
    widget.setStyleSheet(f"{existing}\n{rule}" if existing else rule)
