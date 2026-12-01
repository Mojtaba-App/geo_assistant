"""Persian wording shared by the network clients and the pure parsers."""

CONNECTION_TIMEOUT_S = 20
GENERATION_TIMEOUT_S = 90


def connection_timeout_message() -> str:
    """Explain a connection test that received nothing before its limit."""
    seconds = _persian_digits(CONNECTION_TIMEOUT_S)
    return (
        f"زمان اتصال تمام شد ({seconds} ثانیه پاسخی نرسید). "
        "اگر این سرویس داخلی بدون VPN باز می‌شود، QGIS را از VPN خارج کنید. "
        "اگر فقط از پشت VPN به آن می‌رسید، VPN را روشن نگه دارید و نشانی را بررسی کنید."
    )


def generation_timeout_message() -> str:
    """Explain a generation request that did not finish before its limit."""
    seconds = _persian_digits(GENERATION_TIMEOUT_S)
    return (
        f"زمان تولید تمام شد ({seconds} ثانیه پاسخ کامل نرسید). "
        "مدل داخلی گاهی کند است. اگر سرویس داخل شبکهٔ خودتان است و بدون VPN باز می‌شود، "
        "QGIS را از VPN خارج کنید و دوباره تولید کنید. "
        "اگر دسترسی فقط با VPN ممکن است، VPN باید روشن بماند."
    )


def _persian_digits(value: int) -> str:
    return "".join("۰۱۲۳۴۵۶۷۸۹"[int(digit)] for digit in str(value))
