# انتشار Geo Assistant

این پرونده چک‌لیست انتشار رسمی است. آپلود به [plugins.qgis.org](https://plugins.qgis.org) فقط با حساب خودتان انجام می‌شود.

## قبل از هر نسخه

1. شمارهٔ `version` در `metadata.txt` را بالا ببرید.
2. برای پشتیبانی هم‌زمان 3.x و 4.x این دو را نگه دارید: `qgisMinimumVersion=3.40` و `qgisMaximumVersion=4.99`.
3. در `metadata.txt` فقط **۲–۳ نسخهٔ آخر** را در `changelog` بنویسید تا پنجرهٔ Plugins شلوغ نشود. تاریخچهٔ کامل را در `docs/CHANGELOG.md` نگه دارید. فیلد `about` را هم کوتاه نگه دارید.
4. `python -m pytest tests` را از ریشهٔ افزونه اجرا کنید.
5. با Python خود QGIS این را بزنید (ویندوز یا Flatpak):

   `python-qgis-ltr.bat scripts\smoke_qgis.py`

   `flatpak run --command=python3 org.qgis.qgis scripts/smoke_qgis.py`

6. زیپ تمیز بسازید:

   `python scripts/build_plugin_zip.py`

   خروجی در `qgis-upload/geo_assistant-<version>.zip` است (پوشهٔ محلی؛ وارد گیت نمی‌شود). `tests` / `scripts` / `docs` داخل زیپ نیست؛ فایل‌ها با مجوز `0644` ذخیره می‌شوند و `.bandit` و `.secrets.baseline` برای اسکن مخزن رسمی همراه است.

7. زیپ را با **Plugins → Install from ZIP** روی یک پروفایل تمیز امتحان کنید.

## پرچم experimental

- از **0.10.0** به بعد انتشار عمومی است: `experimental=False`.
- اگر دوباره نسخهٔ آزمایشی آپلود می‌کنید، `experimental=True` بگذارید و نسخه را بالا ببرید.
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
