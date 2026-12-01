"""Keep a window rectangle inside the desktop area above the taskbar."""


def fit_frame(
    left: int,
    top: int,
    width: int,
    height: int,
    area_left: int,
    area_top: int,
    area_width: int,
    area_height: int,
) -> tuple[int, int, int, int]:
    """Return the same rectangle moved and shrunk into the available area."""
    width = min(max(width, 1), max(area_width, 1))
    height = min(max(height, 1), max(area_height, 1))
    left = min(max(left, area_left), area_left + area_width - width)
    top = min(max(top, area_top), area_top + area_height - height)
    return left, top, width, height
