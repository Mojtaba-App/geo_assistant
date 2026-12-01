"""Detect whether a piece of text should run right to left or left to right."""

_LRI = "\u2066"
_PDI = "\u2069"


def first_strong_direction(text: str) -> str:
    """Return ``rtl`` or ``ltr`` from the first strong letter.

    An empty string means the text has no Arabic, Hebrew, or Latin letter yet.
    Digits and punctuation are ignored so they do not flip a field on their own.
    """
    for char in text:
        if _is_rtl_letter(char):
            return "rtl"
        if _is_ltr_letter(char):
            return "ltr"
    return ""


def contains_rtl_letter(text: str) -> bool:
    """Return True when the text contains any Arabic, Persian, or Hebrew letter."""
    return any(_is_rtl_letter(char) for char in text)


def message_base_direction(text: str, default: str = "rtl") -> str:
    """Prefer RTL for mixed Persian lines; otherwise use the first strong letter."""
    if contains_rtl_letter(text):
        return "rtl"
    return first_strong_direction(text) or default


def isolate_ltr_runs(text: str) -> str:
    """Keep number and Latin islands left-to-right inside Persian text."""
    if not contains_rtl_letter(text):
        return text
    parts: list[str] = []
    for kind, chunk in iter_bidi_chunks(text):
        if kind == "ltr":
            parts.append(f"{_LRI}{chunk}{_PDI}")
        else:
            parts.append(chunk)
    return "".join(parts)


def iter_bidi_chunks(text: str):
    """Split mixed text into ``rtl``, ``ltr``, and ``neutral`` chunks."""
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        if _is_rtl_letter(char):
            end = index + 1
            while end < length and (
                _is_rtl_letter(text[end]) or _is_rtl_mark(text[end])
            ):
                end += 1
            yield "rtl", text[index:end]
            index = end
            continue
        end = index + 1
        while end < length and not _is_rtl_letter(text[end]):
            end += 1
        chunk = text[index:end]
        if any(ch.isdigit() or _is_ltr_letter(ch) for ch in chunk):
            yield "ltr", chunk
        else:
            yield "neutral", chunk
        index = end


def _is_rtl_letter(char: str) -> bool:
    code = ord(char)
    return (
        0x0590 <= code <= 0x08FF or 0xFB1D <= code <= 0xFDFF or 0xFE70 <= code <= 0xFEFF
    )


def _is_rtl_mark(char: str) -> bool:
    return char in "\u200c\u200d\u0640"


def _is_ltr_letter(char: str) -> bool:
    return ("A" <= char <= "Z") or ("a" <= char <= "z")
