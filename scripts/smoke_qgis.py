"""Smoke-check imports and dock construction under QGIS Python.

Run with the QGIS interpreter, for example:

    "C:\\Program Files\\QGIS 3.40.15\\bin\\python-qgis-ltr.bat" scripts\\smoke_qgis.py
    flatpak run --command=python3 org.qgis.qgis scripts/smoke_qgis.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parent
if str(PARENT) not in sys.path:
    sys.path.insert(0, str(PARENT))


def main() -> int:
    from geo_assistant.core.i18n import set_language, text
    from geo_assistant.core.limits import MAX_COMPLETION_TOKENS
    from geo_assistant.core.packaging import release_problems
    from geo_assistant.geo_assistant_dockwidget import GeoAssistantDockWidget
    from geo_assistant.ui.prompt_edit import PromptEdit, hint_alignment
    from qgis.core import Qgis  # noqa: F401
    from qgis.PyQt.QtCore import Qt
    from qgis.PyQt.QtWidgets import QApplication

    from geo_assistant import classFactory

    assert MAX_COMPLETION_TOKENS >= 1
    problems = release_problems(ROOT)
    if problems:
        print("Release problems:", problems)
        return 1
    app = QApplication.instance() or QApplication([])
    dock = GeoAssistantDockWidget(None)
    assert dock.windowTitle()
    set_language("fa")
    hint = PromptEdit(text("dialog.refine.hint"))
    assert hint._hint
    assert "مثلاً" in hint._hint
    assert hint_alignment() == Qt.AlignmentFlag.AlignRight
    hint.close()
    set_language("en")
    assert hint_alignment() == Qt.AlignmentFlag.AlignLeft
    set_language("fa")
    dock.close()
    # classFactory needs a real iface; only prove the import path works.
    assert callable(classFactory)
    print("smoke_qgis OK", app.applicationName() or "QApplication")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
