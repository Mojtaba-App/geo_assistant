"""Optional smoke tests that run only under a QGIS Python interpreter."""

from __future__ import annotations

from pathlib import Path

import pytest

qgis_core = pytest.importorskip("qgis.core")


def test_qgis_core_modules_import() -> None:
    from geo_assistant.core.limits import MAX_COMPLETION_TOKENS
    from geo_assistant.core.packaging import release_problems
    from geo_assistant.core.runner import map_context
    from geo_assistant.geo_assistant_dockwidget import GeoAssistantDockWidget

    root = Path(__file__).resolve().parents[1]
    assert MAX_COMPLETION_TOKENS >= 1
    assert release_problems(root) == []
    assert map_context(None) is not None or map_context(None) == ""
    from qgis.PyQt.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    dock = GeoAssistantDockWidget(None)
    assert dock is not None
    assert dock.windowTitle()
    dock.close()
    assert app is not None
