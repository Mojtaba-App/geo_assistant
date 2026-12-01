"""Pick installed Processing lines that match a request.

The caller supplies the lines. This module never invents an algorithm id.
"""

_LIMIT = 40
_FALLBACK = 12
_STEMS = {
    "حریم": ("buffer",),
    "بافر": ("buffer",),
    "برش": ("clip",),
    "اشتراک": ("intersection", "intersect"),
    "فصل": ("intersection", "intersect"),
    "فاصله": ("distance", "nearest"),
    "نزدیک": ("nearest", "distance"),
    "مرکز": ("centroid",),
    "مساحت": ("area",),
    "ادغام": ("dissolve", "union"),
    "مختصات": ("reproject", "warp"),
    "بازنمایی": ("reproject", "warp"),
    "محدوده": ("clip", "extent"),
    "نقطه": ("point",),
    "چندضلعی": ("polygon",),
    "آمار": ("statistics", "zonal"),
    "شیب": ("slope",),
    "سایه": ("hillshade",),
    "الحاق": ("join",),
    "پیوستن": ("join",),
    "انحلال": ("dissolve",),
    "اختلاف": ("difference",),
    "اجتماع": ("union",),
}


def rank_catalog(lines: list[str], prompt: str, limit: int = _LIMIT) -> list[str]:
    """Return at most ``limit`` catalog lines related to ``prompt``."""
    unique = list(dict.fromkeys(lines))
    stems = _stems(prompt)
    latin = _latin_words(prompt)
    scored: list[tuple[int, int, str]] = []
    for index, line in enumerate(unique):
        score = _score(line.lower(), stems, latin)
        if score:
            scored.append((score, index, line))
    scored.sort(key=lambda item: (-item[0], item[1]))
    if scored:
        return [line for _score, _index, line in scored[:limit]]
    native = [line for line in unique if line.lower().startswith("native:")]
    pool = native or unique
    return pool[: min(_FALLBACK, limit)]


def _stems(prompt: str) -> set[str]:
    found: set[str] = set()
    for word, stems in _STEMS.items():
        if word in prompt:
            found.update(stems)
    return found


def _latin_words(prompt: str) -> set[str]:
    words: set[str] = set()
    token = []
    for char in prompt.lower():
        if "a" <= char <= "z":
            token.append(char)
            continue
        if len(token) >= 3:
            words.add("".join(token))
        token = []
    if len(token) >= 3:
        words.add("".join(token))
    return words


def _score(line: str, stems: set[str], latin: set[str]) -> int:
    score = 0
    for stem in stems:
        if stem in line:
            score += 5
    for word in latin:
        if word in line:
            score += 3
    if score and line.startswith("native:"):
        score += 1
    return score
