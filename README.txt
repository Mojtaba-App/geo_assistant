دستیار هوشمند مکانی (Geo Assistant) 0.10.3

مستند کامل در README.md است. این نسخه عمومی است (experimental=False).

این نسخه انجام می‌دهد:
- سازگاری با QGIS 3.40 تا 4.x؛ فونت محلی Vazirmatn؛ تب راهنما
- راهنمای اولین ورود، اعمال اتصال روی همهٔ تب‌ها، پیش‌نویس درخواست، نمونه‌های کوتاه
- پرچم‌های فشرده و صحیح؛ آیکن سبک‌تر؛ دکمهٔ اصلی تولید؛ کش فهرست Processing
- پنل فارسی/انگلیسی؛ تولید، کپی، اجرا، فیلتر، Processing
- LICENSE، docs/RELEASE.md، docs/CHANGELOG.md، و ساخت زیپ در qgis-upload/

این نسخه انجام نمی‌دهد:
- تاریخچهٔ چندمرحله‌ای، کتابخانهٔ بزرگ قالب، جلالی، انتخاب عارضه، فیلد مجازی
- اجرای خودکار Processing و قطع کد در میانهٔ اجرا

آزمون:
python -m pytest tests
python-qgis-ltr.bat scripts\smoke_qgis.py

نصب:
%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant
یا Install from ZIP با خروجی qgis-upload/ از scripts/build_plugin_zip.py

مجوز: GPL-2.0-or-later — LICENSE
نویسنده: program4dev — seyedmojtaba.abbasi@gmail.com
