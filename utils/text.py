"""Detect whether a piece of text should run right to left or left to right."""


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


def _is_rtl_letter(char: str) -> bool:
    code = ord(char)
    return (
        0x0590 <= code <= 0x08FF or 0xFB1D <= code <= 0xFDFF or 0xFE70 <= code <= 0xFEFF
    )


def _is_ltr_letter(char: str) -> bool:
    return ("A" <= char <= "Z") or ("a" <= char <= "z")
