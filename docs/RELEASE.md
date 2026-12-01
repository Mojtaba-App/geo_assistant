# انتشار Geo Assistant

این پرونده چک‌لیست انتشار رسمی است. آپلود به [plugins.qgis.org](https://plugins.qgis.org) فقط با حساب خودتان انجام می‌شود.

## قبل از هر نسخه

1. شمارهٔ `version` در `metadata.txt` را بالا ببرید.
2. `changelog` را کوتاه و دقیق بنویسید.
3. `python -m pytest tests` را از ریشهٔ افزونه اجرا کنید.
4. با Python خود QGIS این را بزنید:

   `python-qgis-ltr.bat scripts\smoke_qgis.py`

5. زیپ تمیز بسازید:

   `python scripts/build_plugin_zip.py`

   خروجی در `dist/geo_assistant-<version>.zip` است و `.git` و `__pycache__` داخلش نیست.

6. زیپ را با **Plugins → Install from ZIP** روی یک پروفایل تمیز امتحان کنید.

## پرچم experimental

- تا وقتی افزونه آزمایشی است، `experimental=True` بماند.
- وقتی برای کاربران عمومی پایدار شد، `experimental=False` کنید و نسخهٔ تازه آپلود کنید.
- با `experimental=True` کاربر باید «Show also experimental plugins» را روشن کند.

## آپلود رسمی

1. در plugins.qgis.org وارد شوید.
2. زیپ ساخته‌شده با `scripts/build_plugin_zip.py` را Upload کنید.
3. اولین بررسی ممکن است چند روز طول بکشد.
4. بعد از تأیید، نصب از Manage and Install Plugins ممکن می‌شود.

## امنیت انتشار

- کلید API داخل زیپ، README، لاگ یا تست‌ها نباشد.
- `homepage` / `repository` / `tracker` به مخزن GitHub درست اشاره کنند.
- `LICENSE` (GPL-2.0) در ریشه باشد.
