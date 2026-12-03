دستیار هوشمند مکانی (Geo Assistant) 0.10.1

مستند کامل در README.md است. این نسخه عمومی است (experimental=False).

این نسخه انجام می‌دهد:
- سازگاری با QGIS 3.40 تا 4.x؛ فونت محلی Vazirmatn؛ تب راهنما
- پیام موفقیت وضعیت بعد از چند ثانیه به «آماده» برمی‌گردد
- پنل فارسی/انگلیسی؛ اتصال جدا برای سه تب؛ تولید، کپی، اجرا، فیلتر، Processing
- LICENSE، docs/RELEASE.md، docs/CHANGELOG.md، و ساخت زیپ با scripts/build_plugin_zip.py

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
