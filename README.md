# دستیار هوشمند مکانی (Geo Assistant)

افزونهٔ فارسی QGIS برای اتصال به سرویس سازگار با OpenAI. تب‌های **کد**، **عبارت** و **پردازش** هر کدام مدل، نشانی و کلید خودشان را دارند.

نسخهٔ فعلی **0.3** است و هنوز آزمایشی است.

## این نسخه چه می‌کند

- پنل را در سمت راست QGIS باز می‌کند.
- در هر سه تب، جداگانه نشانی پایه، کلید API و نام مدل را نگه می‌دارد.
- **تست اتصال** به مسیر `/models` درخواست می‌فرستد و در صورت موفقیت نام مدل‌ها را در فهرست می‌گذارد. اگر ۲۰ ثانیه پاسخی نرسد، پیام تایم‌اوت می‌گوید برای سرویس داخلی چه وقت VPN را قطع کنید و چه وقت روشن نگه دارید.
- آزمایش و تولید را با **لغو** یا کلید `Esc` قطع می‌کند.
- کلید را با `QgsAuthManager` ذخیره می‌کند. اگر رمزنگاری در دسترس نباشد، قبل از نوشتن کلید در تنظیمات معمولی QGIS می‌پرسد.
- برای نشانی غیر از localhost فقط `https` را می‌پذیرد و بررسی SSL را خاموش نمی‌کند.
- هنگام تست اتصال و تولید، نوار پیشرفت نشان می‌دهد. تا وقتی اندازهٔ پاسخ معلوم نباشد نوار متحرک است؛ بعد از آن از راست به نسبت بایت‌های دریافت‌شده پر می‌شود.
- **تولید** درخواست را به مدل همان تب می‌فرستد. میانبر `Ctrl+Enter` همین کار را می‌کند. اگر ۹۰ ثانیه پاسخ کامل نرسد، پیام تایم‌اوت تولید نشان داده می‌شود.
- در تب کد، خروجی کد PyQGIS است. **اجرا** آن را فقط پس از تأیید شما روی نخ اصلی QGIS اجرا می‌کند. پیش از آن هشدار نحوی می‌دهد. این بررسی جعبهٔ امن نیست.
- در تب عبارت، خروجی یک عبارت QGIS است. **اعمال فیلتر** آن را با `QgsExpression` بررسی می‌کند و فیلتر لایه را می‌گذارد. خروجی خالی فیلتر را برمی‌دارد. لایهٔ برداری همین تب به درخواست پیوست می‌شود؛ مقدار عوارض فرستاده نمی‌شود.
- در تب پردازش، مدل فقط از ابزارهای نصب‌شده در جعبه‌ابزار Processing ترتیب مراحل را پیشنهاد می‌دهد. ابزار مخفی، منسوخ و دارای پرچم خطر امنیتی در فهرست نمی‌آید. شناسه‌ای که در همین QGIS نباشد کنار گذاشته می‌شود. **باز کردن ابزار** پنجرهٔ رسمی همان ابزار را باز می‌کند و الگوریتم را از داخل افزونه اجرا نمی‌کند.
- **کپی** خروجی را در حافظه می‌گذارد و **پاک کردن** درخواست و خروجی همان تب را خالی می‌کند.
- مثال فارسی داخل کادر درخواست راست‌چین است. نشانی، کلید، نام مدل و کد چپ‌چین می‌مانند.
- پیام خطا قرمز و راست‌چین است. راهنمای نهایی مدل آبی است تا از پیام خطا جدا دیده شود. پیام پایین را می‌شود انتخاب کرد؛ راست‌کلیک «کپی متن» یا `Ctrl+C` آن را کپی می‌کند. اگر چیزی انتخاب نشده باشد، `Ctrl+C` کل پیام را برمی‌دارد.
- دکمه‌ها آیکن و رنگ جدا دارند.

## این نسخه چه نمی‌کند

- تاریخچهٔ گفتگو، قالب آماده و تابع‌های جلالی هنوز اضافه نشده‌اند.
- انتخاب عارضه و ساخت فیلد مجازی هنوز اضافه نشده‌اند.
- پاسخ مدل به‌صورت جریان (SSE) خوانده نمی‌شود.
- تب پردازش الگوریتم را خودش اجرا نمی‌کند.

## نیازمندی‌ها

- QGIS 3.40 یا جدیدتر (رابط برنامه‌نویسی روی QGIS 3.40.15 بررسی شده است)
- بدون بستهٔ پایتون اضافه. فقط کتابخانهٔ خود QGIS

## نصب

پوشهٔ افزونه باید این مسیر باشد:

`%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant`

در QGIS از **Plugins → Manage and Install Plugins** افزونه را فعال کنید. بعد از تغییر فایل‌ها، Plugin Reloader را یک بار بزنید. اگر پنل نسخهٔ قبلی هنوز باز است، اول آن را ببندید.

## استفاده

1. از منو یا نوارابزار **دستیار مکانی** را باز کنید.
2. در تب **کد** نشانی را تا `/v1` وارد کنید. نمونه: `https://api.openai.com/v1` یا `http://localhost:11434/v1`.
3. برای سرور محلی (Ollama یا LM Studio) کلید را خالی بگذارید. برای سرویس ابری کلید را وارد کنید.
4. **تست اتصال** را بزنید.
5. نام مدل را انتخاب یا تایپ کنید و **ذخیره** را بزنید.
6. همین کار را در تب **عبارت** و تب **پردازش** جداگانه انجام دهید. ذخیرهٔ یک تب، اتصال تب دیگر را عوض نمی‌کند.
7. درخواست را بنویسید و **تولید** را بزنید. بعد، در تب کد **اجرا**، در تب عبارت **اعمال فیلتر**، و در تب پردازش **باز کردن ابزار** را بزنید.

اگر قبلاً فقط یک اتصال ذخیره شده باشد، هر سه تب همان مقدار را نشان می‌دهند تا هر تب جدا ذخیره شود.

## امنیت

- کلید در گزارش QGIS، در بدنهٔ ثبت‌شدهٔ درخواست، و در این پرونده نوشته نمی‌شود.
- کلید داخل نشانی پذیرفته نمی‌شود.
- `http` فقط برای `localhost`، `*.localhost` و `127.0.0.0/8` مجاز است.
- آزمایش اتصال فقط `GET /models` است.
- اجرای کد فقط پس از تأیید شماست و بررسی نحوی جعبهٔ امن نیست.
- تب پردازش `processing.run` را صدا نمی‌زند. فقط شناسهٔ موجود در جعبه‌ابزار را به پنجرهٔ رسمی می‌دهد و پارامتر پیشنهادی مدل را به آن پنجره تزریق نمی‌کند.

## آزمون

آزمون‌های منطقی در پوشهٔ `tests/` هستند و بخشی از همین مخزن‌اند. راز و کلید در آن‌ها نیست. از پوشهٔ افزونه:

`python -m pytest tests`

این آزمون‌ها QGIS را باز نمی‌کنند. پنجرهٔ افزونه داخل QGIS جداگانه کلیک نشده است.

## قبل از انتشار

در `metadata.txt` مقدارهای `homepage`، `repository` و `tracker` هنوز `http://localhost` هستند. پیش از فرستادن به مخزن افزونه‌های QGIS آن‌ها را با نشانی واقعی عوض کنید.

## مجوز

GPL-2.0-or-later. متن سرصفحهٔ فایل‌های پایتون همین مجوز را دارد.

نویسنده: mojtaba abbasi — seyedmojtaba.abbasi@gmail.com

---

# Geo Assistant

Persian QGIS dock for OpenAI-compatible model connections. The **Code**, **Expression**, and **Processing** tabs each keep their own base URL, API key, and model.

Version **0.3** is experimental.

## What this version does

- Opens a dock on the right side of QGIS.
- Stores a separate base URL, API key, and model name on each of the three tabs.
- **Test connection** sends `GET /models` and, on success, fills the model list. If nothing arrives in 20 seconds, the timeout message explains when an internal service should stay on VPN.
- **Cancel** or `Esc` aborts the connection test and generation.
- Stores the key with `QgsAuthManager`. If encrypted storage is unavailable, it asks before writing the key into ordinary QGIS settings.
- Requires `https` except on localhost, and never turns SSL verification off.
- Shows a progress bar during the connection test and generation. It sweeps until the response size is known, then fills from the right by the bytes received.
- **Generate** sends the request to that tab's model. `Ctrl+Enter` does the same. Generation times out after 90 seconds.
- On the Code tab, **Run** executes the output on the QGIS main thread only after confirmation. A syntax scan shows warnings first. That scan is not a sandbox.
- On the Expression tab, **Apply filter** checks the expression with `QgsExpression` and sets the layer filter. An empty output removes the filter. The selected vector layer's name, geometry type, and field names are sent with the request. Feature values are not.
- On the Processing tab, the model may suggest only algorithms installed in the Processing toolbox, in order. Hidden, deprecated, and security-risk algorithms are left out. Unknown ids are dropped. **Open tool** shows the official Processing dialog and does not run the algorithm.
- **Copy** copies the output. **Clear** empties the request and the output of the current tab.
- Persian examples inside the request box are right-aligned. URLs, keys, model names, and code stay left-to-right.
- Errors are red and right-aligned. The model's final guide is blue so it is distinct from an error. The bottom message can be selected. Right-click **کپی متن**, or press `Ctrl+C`. With no selection, `Ctrl+C` copies the whole message.
- Buttons have distinct icons and colors.

## What this version does not do

- Chat history, prompt templates, and Jalali helpers are not included yet.
- Selecting features and adding a virtual field are not included yet.
- Replies are not read as a server-sent stream.
- The Processing tab does not execute algorithms itself.

## Requirements

- QGIS 3.40 or newer (the API was checked against QGIS 3.40.15)
- No extra Python packages

## Install

The plugin directory is:

`%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant`

Enable it in **Plugins → Manage and Install Plugins**. After editing files, run Plugin Reloader once. Close an older copy of the dock first if it is still open.

## Use

1. Open **دستیار مکانی** from the menu or toolbar.
2. On the **Code** tab, set a base URL that ends at `/v1`, such as `https://api.openai.com/v1` or `http://localhost:11434/v1`.
3. Leave the key empty for a local server (Ollama or LM Studio). Enter a key for a hosted API.
4. Click **تست اتصال**.
5. Pick or type a model name and click **ذخیره**.
6. Repeat separately on the **Expression** and **Processing** tabs. Saving one tab does not change the others.
7. Write a request and click **تولید**. Then use **اجرا**, **اعمال فیلتر**, or **باز کردن ابزار** on the matching tab.

An older single connection is shown in all three tabs until each tab is saved on its own.

## Security

- The key is not written to the QGIS log, to the logged request, or to this file.
- A key embedded in the URL is rejected.
- `http` is allowed only for `localhost`, `*.localhost`, and `127.0.0.0/8`.
- The connection test is only `GET /models`.
- Code runs only after confirmation, and the syntax scan is not a sandbox.
- The Processing tab does not call `processing.run`. It passes an installed algorithm id to the official dialog and does not inject model-written parameters.

## Tests

Logic tests live in `tests/` and belong in this repository. They contain no secrets. From the plugin directory:

`python -m pytest tests`

These tests do not launch QGIS. The dock has not been clicked inside the QGIS window.

## Before publishing

`homepage`, `repository`, and `tracker` in `metadata.txt` are still `http://localhost`. Replace them before uploading to the QGIS plugin repository.

## License

GPL-2.0-or-later, as stated in the Python file headers.

Author: mojtaba abbasi — seyedmojtaba.abbasi@gmail.com
