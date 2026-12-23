دستیار هوشمند مکانی (Geo Assistant) 0.10.5

مستند کامل در README.md است. این نسخه عمومی است (experimental=False).

این نسخه انجام می‌دهد:
- سازگاری با QGIS 3.40 تا 4.x؛ فونت محلی Vazirmatn؛ تب راهنمای به‌روز
- شماره نسخه، نوار مرحلهٔ تولید/اجرا، تاریخچه، اصلاح خروجی، نمودار نتیجهٔ اجرا
- نیاز به لایه قبل از تولید یا اصلاح؛ قفل تب‌ها هنگام تولید/اصلاح/تست/اجرا
- رد عبارت Field Calculator در اعمال فیلتر؛ هدایت به SQL ارائه‌دهنده
- اعمال اتصال روی همهٔ تب‌ها؛ پیش‌نویس درخواست؛ نمونه‌های کوتاه
- رنگ وضعیت خواناتر در تم روشن؛ جدول راست‌چین/چپ‌چین در نتیجهٔ اجرا
- خروجی پرونده فقط در پنجرهٔ اجرا: Copy / TXT / HTML / CSV / Excel / PDF
- LICENSE، docs/RELEASE.md، docs/CHANGELOG.md، ساخت زیپ در qgis-upload/

این نسخه انجام نمی‌دهد:
- تاریخچهٔ چندمرحله‌ای، کتابخانهٔ بزرگ قالب، جلالی، انتخاب عارضه، فیلد مجازی
- اجرای خودکار Processing و قطع کد در میانهٔ اجرا
- دکمه‌های ذخیرهٔ پرونده روی پنل اصلی (فقط پنجرهٔ نتیجهٔ اجرا)

آزمون:
python -m pytest tests
python-qgis-ltr.bat scripts\smoke_qgis.py

نصب:
%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant
یا Install from ZIP با خروجی qgis-upload/ از scripts/build_plugin_zip.py

مجوز: GPL-2.0-or-later — LICENSE
نویسنده: program4dev — seyedmojtaba.abbasi@gmail.com
