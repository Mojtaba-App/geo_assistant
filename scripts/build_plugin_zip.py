"""Build a clean Geo Assistant zip for Install from ZIP / plugins.qgis.org.

Usage from the plugin root:

    python scripts/build_plugin_zip.py
    python scripts/build_plugin_zip.py --out qgis-upload
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))

from geo_assistant.core.packaging import (
    PLUGIN_FOLDER_NAME,
    iter_plugin_files,
    release_problems,
    zip_member_name,
)

_FILE_MODE = 0o644


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "qgis-upload",
        help="Directory for the upload zip (default: qgis-upload)",
    )
    args = parser.parse_args()
    problems = release_problems(ROOT)
    if problems:
        print("Release checks failed:")
        for item in problems:
            print(f"  - {item}")
        return 1
    version = _read_version(ROOT / "metadata.txt")
    args.out.mkdir(parents=True, exist_ok=True)
    target = args.out / f"{PLUGIN_FOLDER_NAME}-{version}.zip"
    files = iter_plugin_files(ROOT)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            relative = path.relative_to(ROOT)
            _write_file(archive, path, zip_member_name(relative))
    print(f"Wrote {target} ({len(files)} files)")
    return 0


def _write_file(archive: zipfile.ZipFile, path: Path, arcname: str) -> None:
    """Store files as non-executable 0644 to avoid permission scan noise."""
    info = zipfile.ZipInfo(arcname)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (_FILE_MODE & 0xFFFF) << 16
    modified = time.localtime(path.stat().st_mtime)
    info.date_time = modified[:6]
    archive.writestr(info, path.read_bytes())


def _read_version(metadata: Path) -> str:
    match = re.search(r"(?m)^version=(.+)$", metadata.read_text(encoding="utf-8"))
    if not match:
        return "0.0"
    return match.group(1).strip()


if __name__ == "__main__":
    raise SystemExit(main())
