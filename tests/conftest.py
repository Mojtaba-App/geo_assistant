"""Make the plugin importable when pytest is started inside this folder."""

import sys
from pathlib import Path

_PLUGIN = Path(__file__).resolve().parents[1]
_PARENT = _PLUGIN.parent
sys.path.insert(0, str(_PARENT))
sys.path[:] = [entry for entry in sys.path if Path(entry or ".").resolve() != _PLUGIN]
