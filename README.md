# دستیار هوشمند مکانی (Geo Assistant)

افزونهٔ فارسی QGIS برای اتصال به یک سرویس سازگار با OpenAI. هر کدام از تب‌های **کد** و **عبارت** مدل، نشانی و کلید خودش را دارد.

نسخهٔ فعلی **0.2** است و هنوز آزمایشی است.

## این نسخه چه می‌کند

- پنل را در سمت راست QGIS باز می‌کند.
- در تب کد و تب عبارت، جداگانه این‌ها را نگه می‌دارد: نشانی پایه، کلید API و نام مدل.
- با دکمهٔ **تست اتصال** به مسیر `/models` درخواست می‌فرستد و در صورت موفقیت نام مدل‌ها را در فهرست می‌گذارد.
- آزمایش را با **لغو** یا کلید `Esc` قطع می‌کند.
- کلید را با `QgsAuthManager` ذخیره می‌کند. اگر رمزنگاری در دسترس نباشد، قبل از نوشتن کلید در تنظیمات معمولی QGIS می‌پرسد.
- برای نشانی غیر از localhost فقط `https` را می‌پذیرد و بررسی SSL را خاموش نمی‌کند.
- دکمهٔ **تولید** درخواست را به مدل همان تب می‌فرستد و کد یا عبارت را در خروجی می‌گذارد.
- دکمهٔ **اجرا** کد خروجی را فقط پس از تأیید شما، روی نخ اصلی QGIS اجرا می‌کند. پیش از آن یک بررسی نحوی هشدار می‌دهد. این بررسی جعبهٔ امن نیست.
- دکمهٔ **اعمال فیلتر** عبارت خروجی را با `QgsExpression` بررسی می‌کند و فیلتر لایه می‌کند. اگر خروجی خالی باشد، فیلتر برداشته می‌شود.
- دکمهٔ **کپی** خروجی را در حافظه می‌گذارد و **پاک کردن** درخواست و خروجی را خالی می‌کند.
- متن فارسیِ درخواست راست‌چین است. نشانی، کلید و کد چپ‌چین می‌مانند. پیام‌ها قرمز و راست‌چین‌اند.

## این نسخه چه نمی‌کند

- تاریخچهٔ گفتگو، قالب آماده و تابع‌های جلالی هنوز اضافه نشده‌اند.
- انتخاب عارضه و ساخت فیلد مجازی هنوز اضافه نشده‌اند.

## نیازمندی‌ها

- QGIS 3.40 یا جدیدتر (روی QGIS 3.40.15 بررسی شده است)
- بدون بستهٔ پایتون اضافه. فقط کتابخانهٔ خود QGIS

## نصب

پوشهٔ افزونه باید این مسیر باشد:

`%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant`

در QGIS از **Plugins → Manage and Install Plugins** افزونه را فعال کنید. بعد از تغییر فایل‌ها، Plugin Reloader را یک بار بزنید. اگر پنل نسخهٔ قبلی هنوز باز است، اول آن را ببندید.

## استفاده

1. از منو یا نوارابزار **دستیار مکانی** را باز کنید.
2. در تب **کد** نشانی را تا `/v1` وارد کنید. نمونه: `https://api.openai.com/v1` یا `http://localhost:11434/v1`.
3. برای سرور محلی (Ollama یا LM Studio) کلید را خالی بگذارید. برای سرویس ابری کلید را وارد کنید.
4. **تست اتصال** را بزنید. پیام نتیجه زیر فرم و پایین پنل، قرمز و راست‌چین است.
5. نام مدل را انتخاب یا تایپ کنید و **ذخیره** را بزنید.
6. همین کار را در تب **عبارت** با مدل دیگر تکرار کنید. ذخیرهٔ یک تب، اتصال تب دیگر را عوض نمی‌کند.

اگر قبلاً فقط یک اتصال ذخیره شده باشد، هر دو تب همان مقدار را نشان می‌دهند تا هر تب جدا ذخیره شود.

## امنیت

- کلید در گزارش QGIS و در خروجی این پرونده نوشته نمی‌شود.
- کلید داخل نشانی پذیرفته نمی‌شود.
- `http` فقط برای `localhost`، `*.localhost` و `127.0.0.0/8` مجاز است.
- آزمایش اتصال فقط `GET /models` است و کدی روی پروژه اجرا نمی‌کند.

## قبل از انتشار

در `metadata.txt` مقدارهای `homepage`، `repository` و `tracker` هنوز `http://localhost` هستند. پیش از فرستادن به مخزن افزونه‌های QGIS آن‌ها را با نشانی واقعی عوض کنید.

## مجوز

GPL-2.0-or-later. متن سرصفحهٔ فایل‌های پایتون همین مجوز را دارد.

نویسنده: mojtaba abbasi — seyedmojtaba.abbasi@gmail.com

---

# Geo Assistant

Persian QGIS dock for OpenAI-compatible model connections. The **Code** tab and the **Expression** tab each keep their own base URL, API key, and model.

Version **0.2** is experimental.

## What this version does

- Opens a dock on the right side of QGIS.
- Stores a separate base URL, API key, and model name on each tab.
- **Test connection** sends `GET /models` and, on success, fills the model list.
- **Cancel** or `Esc` aborts that request.
- Stores the key with `QgsAuthManager`. If encrypted storage is unavailable, it asks before writing the key into ordinary QGIS settings.
- Requires `https` except on localhost, and never turns SSL verification off.
- **Generate** sends the request to that tab's model and puts code or an expression in the output.
- **Run** executes the output on the QGIS main thread only after confirmation. A syntax scan shows warnings first. That scan is not a sandbox.
- **Apply filter** checks the expression with `QgsExpression` and sets the layer filter. An empty output removes the filter.
- **Copy** copies the output. **Clear** empties the request and the output.
- Persian requests and messages are right-aligned. URLs, keys, and code stay left-to-right. Messages are red.

## What this version does not do

- Chat history, prompt templates, and Jalali helpers are not included yet.
- Selecting features and adding a virtual field are not included yet.

## Requirements

- QGIS 3.40 or newer (checked against QGIS 3.40.15)
- No extra Python packages

## Install

The plugin directory is:

`%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant`

Enable it in **Plugins → Manage and Install Plugins**. After editing files, run Plugin Reloader once. Close an older copy of the dock first if it is still open.

## Use

1. Open **دستیار مکانی** from the menu or toolbar.
2. On the **Code** tab, set a base URL that ends at `/v1`, such as `https://api.openai.com/v1` or `http://localhost:11434/v1`.
3. Leave the key empty for a local server (Ollama or LM Studio). Enter a key for a hosted API.
4. Click **تست اتصال**. The result is red and right-aligned.
5. Pick or type a model name and click **ذخیره**.
6. Repeat on the **Expression** tab with the other model. Saving one tab does not change the other.

An older single connection is shown in both tabs until each tab is saved on its own.

## Security

- The key is not written to the QGIS log or to this file.
- A key embedded in the URL is rejected.
- `http` is allowed only for `localhost`, `*.localhost`, and `127.0.0.0/8`.
- The connection test is only `GET /models`. It does not run code in the project.

## Before publishing

`homepage`, `repository`, and `tracker` in `metadata.txt` are still `http://localhost`. Replace them before uploading to the QGIS plugin repository.

## License

GPL-2.0-or-later, as stated in the Python file headers.

Author: mojtaba abbasi — seyedmojtaba.abbasi@gmail.com
