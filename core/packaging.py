"""Rules for a clean plugin zip ready for plugins.qgis.org."""

from __future__ import annotations

import hashlib
import re
from configparser import ConfigParser, ParsingError
from pathlib import Path

PLUGIN_FOLDER_NAME = "geo_assistant"

_SKIP_DIR_NAMES = frozenset(
    {
        ".git",
        ".github",
        ".cursor",
        ".pytest_cache",
        ".ruff_cache",
        ".venv",
        "venv",
        "__pycache__",
        "canvases",
        "agent-transcripts",
        "terminals",
        "dist",
        "qgis-upload",
        # Keep local/dev-only trees out of plugins.qgis.org uploads.
        "tests",
        "scripts",
        "docs",
    }
)
_SKIP_FILE_SUFFIXES = (".pyc", ".pyo", ".zip", ".db")
_SKIP_FILE_NAMES = frozenset(
    {
        ".gitignore",
        ".gitattributes",
        ".DS_Store",
        "resources.qrc",
        "symbology-style.db",
        "README.html",
    }
)
_EXTRA_ROOT_FILES = (".bandit", ".secrets.baseline")
_REQUIRED_FILES = (
    "metadata.txt",
    "LICENSE",
    "__init__.py",
    "icon.png",
    "README.md",
    ".bandit",
    ".secrets.baseline",
    "fonts/vazirmatn/OFL.txt",
    "fonts/vazirmatn/NOTICE.txt",
    "fonts/vazirmatn/Vazirmatn-Regular.ttf",
    "fonts/vazirmatn/Vazirmatn-Bold.ttf",
)
_VAZIR_HASHES = {
    "Vazirmatn-Regular.ttf": (
        "b69fd4c680b8f3f225feabcc655a2c585d97627b8f5f5c0f9985e894069f3a56"
    ),
    "Vazirmatn-Medium.ttf": (
        "b986623e4ddef10755e04be39f8ea7bcb1dc08bfe8dd0aa6af395736f256ad4a"
    ),
    "Vazirmatn-SemiBold.ttf": (
        "3f239d8364c14ee32c46b6839fa197c28958358b82a9673d2c6acc8506d78bc5"
    ),
    "Vazirmatn-Bold.ttf": (
        "f635fdbea28f265de395ba83b4b1570dcf2f58d13c65469e61903b1c2d2ae723"
    ),
}
_FORBIDDEN_IMPORT = re.compile(
    r"(?m)^\s*(?:from|import)\s+(PyQt5|PyQt6|PySide2|PySide6)\b"
)
_METADATA_FIELD = re.compile(r"(?m)^(?P<key>[A-Za-z0-9_]+)=(?P<value>.+)$")
_PLUGIN_ROOT = Path(__file__).resolve().parents[1]
_CACHED_VERSION: str | None = None


def metadata_fields(root: Path | None = None) -> dict[str, str]:
    """Parse ``key=value`` rows from ``metadata.txt`` (Plugin Manager source)."""
    path = (root or _PLUGIN_ROOT) / "metadata.txt"
    text = path.read_text(encoding="utf-8")
    return {
        match.group("key"): match.group("value").strip()
        for match in _METADATA_FIELD.finditer(text)
    }


def plugin_version(root: Path | None = None) -> str:
    """Return the installed plugin version from ``metadata.txt``.

    Cached for the default plugin root so the dock and Help stay in sync
    with Plugin Manager without re-reading the file on every retranslate.
    """
    global _CACHED_VERSION
    if root is None and _CACHED_VERSION is not None:
        return _CACHED_VERSION
    version = metadata_fields(root).get("version", "").strip()
    if not version:
        raise ValueError("metadata.txt has no version")
    if root is None:
        _CACHED_VERSION = version
    return version


def iter_plugin_files(root: Path) -> list[Path]:
    """Return files that belong in the release zip, relative paths later."""
    root = root.resolve()
    found: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if _skip_relative(relative):
            continue
        found.append(path)
    # pathlib globs skip dotfiles; security config must ship at plugin root.
    for name in _EXTRA_ROOT_FILES:
        path = root / name
        if path.is_file() and path not in found:
            found.append(path)
    return sorted(found, key=lambda item: item.relative_to(root).as_posix())


def release_problems(root: Path) -> list[str]:
    """Return human-readable blockers before packaging or upload."""
    root = root.resolve()
    problems: list[str] = []
    for name in _REQUIRED_FILES:
        if not (root / name).is_file():
            problems.append(f"missing required file: {name}")
    metadata = root / "metadata.txt"
    if metadata.is_file():
        text = metadata.read_text(encoding="utf-8")
        fields = metadata_fields(root)
        if fields.get("homepage") != "https://github.com/Mojtaba-App/geo_assistant":
            problems.append("metadata homepage is not the GitHub project URL")
        if fields.get("tracker") != "https://github.com/Mojtaba-App/geo_assistant/issues":
            problems.append("metadata tracker is not the GitHub Issues URL")
        if fields.get("repository") != "https://github.com/Mojtaba-App/geo_assistant":
            problems.append("metadata repository is not the GitHub project URL")
        if not fields.get("version"):
            problems.append("metadata has no version")
        problems.extend(_version_range_problems(fields))
        problems.extend(_metadata_parse_problems(text))
    license_text = (
        (root / "LICENSE").read_text(encoding="utf-8")
        if (root / "LICENSE").is_file()
        else ""
    )
    if license_text and "GNU GENERAL PUBLIC LICENSE" not in license_text:
        problems.append("LICENSE does not look like GPL")
    problems.extend(_forbidden_import_problems(root))
    problems.extend(_font_problems(root))
    problems.extend(_security_config_problems(root))
    return problems


def _security_config_problems(root: Path) -> list[str]:
    """Require Bandit/secrets config so plugins.qgis.org can validate cleanly."""
    problems: list[str] = []
    bandit = root / ".bandit"
    if bandit.is_file():
        text = bandit.read_text(encoding="utf-8")
        if "B102" not in text:
            problems.append(".bandit must skip B102 for confirmed Run exec")
    else:
        problems.append("missing required file: .bandit")
    if not (root / ".secrets.baseline").is_file():
        problems.append("missing required file: .secrets.baseline")
    return problems


def _font_problems(root: Path) -> list[str]:
    """Require the local Vazirmatn files and verify known release hashes."""
    problems: list[str] = []
    font_dir = root / "fonts" / "vazirmatn"
    ofl = font_dir / "OFL.txt"
    if ofl.is_file():
        ofl_text = ofl.read_text(encoding="utf-8", errors="replace")
        if "SIL OPEN FONT LICENSE" not in ofl_text:
            problems.append("fonts/vazirmatn/OFL.txt is not SIL OFL")
    for name, digest in _VAZIR_HASHES.items():
        path = font_dir / name
        if not path.is_file():
            problems.append(f"missing bundled font: fonts/vazirmatn/{name}")
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != digest:
            problems.append(f"font hash mismatch: fonts/vazirmatn/{name}")
    return problems


def _version_range_problems(fields: dict[str, str]) -> list[str]:
    """Require an explicit 3.40-4.x range so QGIS 4 loads the plugin."""
    problems: list[str] = []
    minimum = fields.get("qgisMinimumVersion", "")
    maximum = fields.get("qgisMaximumVersion", "")
    if _version_tuple(minimum) < (3, 40):
        problems.append("qgisMinimumVersion must be at least 3.40")
    if not maximum:
        problems.append("qgisMaximumVersion is required for QGIS 3 and 4 support")
    elif _version_tuple(maximum) < (4, 0):
        problems.append("qgisMaximumVersion must be at least 4.0 for QGIS 4 support")
    return problems


def _metadata_parse_problems(text: str) -> list[str]:
    """Catch unindented changelog lines and other ConfigParser-breaking rows."""
    try:
        parser = ConfigParser()
        parser.read_string(text)
    except ParsingError as exc:
        return [f"metadata.txt is not parseable: {exc}"]
    if "general" not in parser:
        return ["metadata.txt has no [general] section"]
    return []


def _forbidden_import_problems(root: Path) -> list[str]:
    """Reject direct Qt binding imports; plugins must use qgis.PyQt."""
    problems: list[str] = []
    for path in iter_plugin_files(root):
        if path.suffix != ".py":
            continue
        text = path.read_text(encoding="utf-8")
        match = _FORBIDDEN_IMPORT.search(text)
        if match:
            relative = path.relative_to(root).as_posix()
            problems.append(
                f"{relative} imports {match.group(1)}; use qgis.PyQt instead"
            )
    return problems


def _version_tuple(value: str) -> tuple[int, ...]:
    parts: list[int] = []
    for item in value.strip().split("."):
        if not item.isdigit():
            break
        parts.append(int(item))
    return tuple(parts) if parts else (0,)


def zip_member_name(relative: Path) -> str:
    """Prefix every zip entry with the plugin folder name."""
    return f"{PLUGIN_FOLDER_NAME}/{relative.as_posix()}"


def _skip_relative(relative: Path) -> bool:
    if any(part in _SKIP_DIR_NAMES for part in relative.parts[:-1]):
        return True
    name = relative.name
    if name in _SKIP_FILE_NAMES:
        return True
    return bool(name.endswith(_SKIP_FILE_SUFFIXES))
