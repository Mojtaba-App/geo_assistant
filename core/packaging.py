"""Rules for a clean plugin zip ready for plugins.qgis.org."""

from __future__ import annotations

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
    }
)
_SKIP_FILE_SUFFIXES = (".pyc", ".pyo", ".zip")
_SKIP_FILE_NAMES = frozenset({".gitignore", ".gitattributes", ".DS_Store"})
_REQUIRED_FILES = (
    "metadata.txt",
    "LICENSE",
    "__init__.py",
    "icon.png",
    "README.md",
)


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
    return found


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
        if "homepage=https://github.com/Mojtaba-App/geo_assistant" not in text:
            problems.append("metadata homepage is not the GitHub project URL")
        if "tracker=https://github.com/Mojtaba-App/geo_assistant/issues" not in text:
            problems.append("metadata tracker is not the GitHub Issues URL")
        if "repository=https://github.com/Mojtaba-App/geo_assistant" not in text:
            problems.append("metadata repository is not the GitHub project URL")
        if "version=" not in text:
            problems.append("metadata has no version")
    license_text = (
        (root / "LICENSE").read_text(encoding="utf-8")
        if (root / "LICENSE").is_file()
        else ""
    )
    if license_text and "GNU GENERAL PUBLIC LICENSE" not in license_text:
        problems.append("LICENSE does not look like GPL")
    return problems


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
