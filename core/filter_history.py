"""Remember one previous subset string per layer, in memory only."""


class FilterHistory:
    """Undo stack of depth one. It does not read or write the layer itself."""

    def __init__(self) -> None:
        self._previous: dict[str, str] = {}

    def remember(self, layer_id: str, previous: str) -> None:
        """Store the subset that was active before the latest change."""
        if layer_id:
            self._previous[layer_id] = previous

    def undo(self, layer_id: str) -> str | None:
        """Return the stored subset once, then forget it."""
        if not layer_id:
            return None
        return self._previous.pop(layer_id, None)
