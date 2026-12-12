"""Detect Field Calculator expressions that cannot be used as layer subset SQL."""

from __future__ import annotations

import re

# Tokens/functions that belong to QgsExpression / Field Calculator, not OGR subset SQL.
_CALC_MARKERS = (
    "$geometry",
    "$area",
    "$length",
    "$perimeter",
    "$id",
    "$currentfeature",
    "$x",
    "$y",
    "$z",
    "$m",
    "@layer",
    "@parent",
    "@feature",
    "@value",
)
_CALC_FUNCS = re.compile(
    r"(?i)\b("
    r"area|length|perimeter|transform|layer_property|buffer|centroid|"
    r"make_point|make_line|make_polygon|aggregate|attribute|get_feature|"
    r"geometry|intersects|contains|within|overlaps|touches|crosses|"
    r"distance|bounds|geom_from_wkt|geom_from_gml"
    r")\s*\("
)
_DOLLAR_VAR = re.compile(r"\$[A-Za-z_]\w*")


def looks_like_field_calculator(expression: str) -> bool:
    """True when the text looks like a Field Calculator / QgsExpression, not subset SQL."""
    source = expression.strip()
    if not source:
        return False
    lowered = source.lower()
    for marker in _CALC_MARKERS:
        if marker.lower() in lowered:
            return True
    if _DOLLAR_VAR.search(source):
        return True
    return _CALC_FUNCS.search(source) is not None
