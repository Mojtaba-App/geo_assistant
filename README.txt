دستیار هوشمند مکانی (Geo Assistant) 0.6

مستند کامل در README.md است. این نسخه آزمایشی است.

این نسخه انجام می‌دهد:
- پنل فارسی و انگلیسی با فا و EN، تناسب پنل شناور، اسکرول اتصال و وضعیت
- اتصال جدا برای سه تب؛ هشدار هزینه برای نشانی ابری؛ سقف توکن تولید
- اجرای کد پس از خلاصهٔ ریسک و تأیید؛ لغو وسط اجرا ممکن نیست
- نتیجهٔ اجرا در پنجرهٔ بزرگ قابل کپی؛ فیلتر با برگشت یک‌مرحله‌ای؛ باز کردن Processing رسمی
- LICENSE، چک‌لیست انتشار در docs/RELEASE.md، و ساخت زیپ با scripts/build_plugin_zip.py

این نسخه انجام نمی‌دهد:
- تاریخچهٔ چندمرحله‌ای، قالب آماده، جلالی، انتخاب عارضه، فیلد مجازی
- اجرای خودکار Processing و قطع کد در میانهٔ اجرا

آزمون:
python -m pytest tests
python-qgis-ltr.bat scripts\smoke_qgis.py

نصب:
%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant
یا Install from ZIP با خروجی scripts/build_plugin_zip.py

مجوز: GPL-2.0-or-later — LICENSE
نویسنده: mojtaba abbasi — seyedmojtaba.abbasi@gmail.com
