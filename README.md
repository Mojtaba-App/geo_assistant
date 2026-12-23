# دستیار هوشمند مکانی (Geo Assistant)

افزونهٔ دوزبانهٔ QGIS برای اتصال به سرویس سازگار با OpenAI. تب‌های **کد**، **عبارت** و **پردازش** هر کدام مدل، نشانی و کلید خودشان را دارند.

نسخهٔ فعلی **0.10.5** است (انتشار عمومی؛ `experimental=False`).

## این نسخه چه می‌کند

- پنل را در سمت راست QGIS باز می‌کند. اگر پنل شناور باشد، اندازهٔ آن با فضای قابل‌استفادهٔ صفحه هماهنگ می‌شود تا زیر نوار وظیفهٔ ویندوز نرود. بخش اتصال و پیام وضعیت اسکرول دارند تا محتوای بلند، دکمه‌ها را نپوشاند.
- دکمهٔ **فا** یا **EN**، همراه با پرچم فشرده و صحیح (ایران و بریتانیا)، زبان دکمه‌ها، تب‌ها، نمونه‌ها، هشدارها، پنجره‌ها و راهنمای افزونه را همان لحظه عوض می‌کند. فارسی راست‌چین و انگلیسی چپ‌چین است. انتخاب در تنظیمات QGIS می‌ماند و کلید API نیست. توضیح مدل در درخواست بعدی به زبان انتخاب‌شده خواسته می‌شود. متنی که مدل قبلاً نوشته همان زبان خودش می‌ماند.
- شمارهٔ نسخه کنار دکمه‌های زبان و در تب راهنما دیده می‌شود. نوار بالا دو مرحله را نشان می‌دهد: ۱ تولید، ۲ اجرا / اعمال فیلتر / باز کردن ابزار.
- در هر سه تب، جداگانه نشانی پایه، کلید API و نام مدل را نگه می‌دارد. **ذخیره** و **اعمال روی همهٔ تب‌ها** تا کامل بودن نشانی و مدل انجام نمی‌شود؛ برای سرویس غیرمحلی کلید هم لازم است. اگر هنوز نشانی/مدل نباشد، پیام راهنمای سه‌مرحله‌ای نشان داده می‌شود.
- پیش‌نویس درخواست هر تب و آخرین تب باز در تنظیمات QGIS می‌ماند (بدون کلید).
- **تست اتصال** به مسیر `/models` درخواست می‌فرستد و در صورت موفقیت نام مدل‌ها را در فهرست می‌گذارد. اگر ۲۰ ثانیه پاسخی نرسد، پیام تایم‌اوت می‌گوید برای سرویس داخلی چه وقت VPN را قطع کنید و چه وقت روشن نگه دارید.
- آزمایش و تولید را با **لغو** یا کلید `Esc` قطع می‌کند.
- کلید را با `QgsAuthManager` ذخیره می‌کند. اگر رمزنگاری در دسترس نباشد، قبل از نوشتن کلید در تنظیمات معمولی QGIS می‌پرسد.
- برای نشانی غیر از localhost فقط `https` را می‌پذیرد و بررسی SSL را خاموش نمی‌کند.
- هنگام تست اتصال و تولید، نوار پیشرفت نشان می‌دهد. تا وقتی اندازهٔ پاسخ معلوم نباشد نوار متحرک است؛ بعد از آن از راست به نسبت بایت‌های دریافت‌شده پر می‌شود. پیام وضعیت، ثانیهٔ سپری‌شده را هم نشان می‌دهد.
- پس از تست یا ذخیرهٔ موفق، اگر نشانی و مدل هر دو باشند، فرم اتصال جمع می‌شود و فقط نام مدل و میزبان با دکمهٔ «ویرایش اتصال» می‌ماند. باز کردن پنل با اتصال ذخیره‌شده هم همین حالت را نشان می‌دهد. خطا فرم را دوباره باز می‌کند.
- دکمه‌های Ollama و LM Studio فقط نشانی محلی را در فرم می‌گذارند. کلید ذخیره‌شده تا زدن «ذخیره» عوض نمی‌شود.
- **تولید** درخواست را به مدل همان تب می‌فرستد (`Ctrl+Enter`). بدون لایهٔ برداری ارسال نمی‌شود: در هر سه تب لایه از فهرست همان تب انتخاب می‌شود. اگر ۹۰ ثانیه پاسخ کامل نرسد تایم‌اوت می‌آید. تکرار همان متن بعد از خطا، یک‌بار متن خطا را هم می‌فرستد.
- دکمهٔ **تاریخچه** کنار اجرا / اعمال فیلتر / باز کردن ابزار، تا ۱۲ اقدام قبلی همان تب را نشان می‌دهد و با انتخاب، درخواست و خروجی را برمی‌گرداند. کلید API ذخیره نمی‌شود.
- دکمه‌های نمونه متن آماده می‌گذارند و در صورت پر بودن کادر جایگزین می‌کنند.
- **تولید** دکمهٔ اصلی است. **اجرا** / **اعمال فیلتر** / **باز کردن ابزار** تا داشتن خروجی غیرفعال‌اند.
- **اصلاح** بعد از داشتن خروجی فعال می‌شود. یک توضیح کوتاه می‌گیرد، درخواست اصلی و خروجی فعلی را به مدل می‌فرستد، و خودش اجرا / فیلتر / باز کردن ابزار را انجام نمی‌دهد.
- تا وقتی تولید، اصلاح، تست اتصال یا اجرا در جریان است، تب‌ها و دکمه‌های دیگر قفل‌اند؛ فقط لغو همان کار فعال می‌ماند.
- در تب کد، **اجرا** پس از خلاصهٔ ریسک و تأیید روی نخ اصلی QGIS اجرا می‌شود. نتیجه در پنجرهٔ جدا باز می‌شود: جدول‌ها با عنوان فارسی راست‌چین و مقادیر لاتین/عددی چپ‌چین؛ دکمه‌های **Copy / TXT / HTML / CSV / Excel / PDF** فقط در همان پنجره‌اند (نه در پنل اصلی). اگر خروجی جدول عددی باشد، آیکون نمودار میله‌ای و در صورت مقادیر مثبت آیکون نمودار دایره‌ای هم همان‌جا ظاهر می‌شود؛ واحد مثل `ha` / `n` / `%` کنار عدد می‌آید.
- در تب عبارت، **اعمال فیلتر** فقط شرط SQL ارائه‌دهنده (مثل OGR) را می‌پذیرد؛ عبارت Field Calculator مثل `$geometry` یا `area()` رد می‌شود و پیام روشن می‌آید.
- زمینهٔ درخواست شامل CRS، تعداد لایه‌ها، عوارض انتخاب‌شده و نام/نوع فیلد است؛ مقدار عوارض فرستاده نمی‌شود.
- در تب پردازش، مدل فقط از ابزارهای نصب‌شده پیشنهاد می‌دهد؛ فهرست بین درخواست‌های همان نشست کش می‌شود. **باز کردن ابزار** فقط دیالوگ رسمی را باز می‌کند و الگوریتم را داخل افزونه اجرا نمی‌کند.
- در پنل اصلی، **کپی** و **پاک کردن** برای خروجی همان تب‌اند.
- پیام وضعیت در تم روشن با پنل رنگی خواناتر است (پیشرفت/راهنما آبی‌خاکستری، موفقیت سبز، خطا قرمز، راهنمای مدل آبی).
- تب **راهنما** همین جریان را دوزبانه و کوتاه شرح می‌دهد.

## این نسخه چه نمی‌کند

- تاریخچهٔ چندمرحله‌ای گفتگو و تابع‌های جلالی هنوز اضافه نشده‌اند. فقط یک خطای قبلی، آن هم برای تکرار همان درخواست، فرستاده می‌شود. نمونه‌های کوتاه در هر تب هست؛ کتابخانهٔ قالب بزرگ نیست.
- انتخاب عارضه و ساخت فیلد مجازی هنوز اضافه نشده‌اند.
- پاسخ مدل به‌صورت جریان (SSE) خوانده نمی‌شود.
- تب پردازش الگوریتم را خودش اجرا نمی‌کند.
- اجرای کد در نخ جدا نیست؛ برای ایمنی PyQGIS همان نخ اصلی می‌ماند.

## نیازمندی‌ها

- QGIS **3.40 تا 4.x** (`qgisMinimumVersion=3.40` و `qgisMaximumVersion=4.99`)
- بدون بستهٔ پایتون اضافه. فقط کتابخانهٔ خود QGIS (`qgis.PyQt`؛ بدون import مستقیم PyQt5/PyQt6)
- فونت UI محلی **Vazirmatn** (OFL، نسخهٔ v33.003 در `fonts/vazirmatn`)؛ پنل کد monospace سیستم می‌ماند


## نصب

پوشهٔ افزونه باید این مسیر باشد:

`%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant`

در QGIS از **Plugins → Manage and Install Plugins** افزونه را فعال کنید. بعد از تغییر فایل‌ها، Plugin Reloader را یک بار بزنید. اگر پنل نسخهٔ قبلی هنوز باز است، اول آن را ببندید.

## استفاده

1. از منو یا نوارابزار **دستیار مکانی** را باز کنید و با **فا** / **EN** زبان را انتخاب کنید.
2. نشانی را تا `/v1` وارد کنید (نمونه ابری: `https://api.openai.com/v1`؛ محلی: Ollama / LM Studio یا `http://127.0.0.1:11434/v1`).
3. برای محلی کلید را خالی بگذارید؛ برای ابری کلید را وارد کنید. **تست اتصال**، سپس **ذخیره**. اگر یک اتصال برای هر سه تب کافی است، **اعمال روی همهٔ تب‌ها** را بزنید.
4. لایهٔ برداری را آماده کنید (فعال در تب کد، یا انتخاب‌شده در تب عبارت/پردازش).
5. درخواست را بنویسید یا از نمونه استفاده کنید و **تولید** را بزنید.
6. بعد از تولید: در تب کد **اجرا** (و در پنجرهٔ نتیجه در صورت نیاز Copy/TXT/HTML/CSV/Excel/PDF)، در تب عبارت **اعمال فیلتر**، در تب پردازش **باز کردن ابزار**.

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

این آزمون‌ها جهت متن، جداسازی عدد در خط مخلوط، اتصال، اسکن کد، و پارس پاسخ را پوشش می‌دهند. QGIS را باز نمی‌کنند. پنجرهٔ افزونه داخل QGIS جداگانه کلیک نشده است.

## قبل از انتشار

چک‌لیست کامل در `docs/RELEASE.md` است. زیپ تمیز:

`python scripts/build_plugin_zip.py`

زیپ در `qgis-upload/geo_assistant-<version>.zip` می‌ماند و این پوشه وارد گیت نمی‌شود.

دود تست با Python خود QGIS:

`python-qgis-ltr.bat scripts\smoke_qgis.py`

در `metadata.txt` مقدارهای `homepage` و `repository` برابر `https://github.com/Mojtaba-App/geo_assistant` هستند و `tracker` به صفحهٔ Issues همان مخزن می‌رود. `LICENSE` همان GPL-2.0 است.

## مجوز

GPL-2.0-or-later. متن سرصفحهٔ فایل‌های پایتون همین مجوز را دارد.

نویسنده: program4dev — seyedmojtaba.abbasi@gmail.com

---

# Geo Assistant

Bilingual QGIS dock for OpenAI-compatible model connections. The **Code**, **Expression**, and **Processing** tabs each keep their own base URL, API key, and model.

Version **0.10.5** is the public Plugin Manager release (`experimental=False`).

## What this version does

- Opens a dock on the right side of QGIS. A floating dock is sized to the usable screen area so it does not sit under the Windows taskbar. The connection block and status line scroll, so long text does not cover the buttons.
- **فا** and **EN**, each with a compact correct flag (Iran and UK), switch buttons, tabs, samples, warnings, dialogs, and plugin guidance immediately. Persian is right to left and English is left to right. The choice is stored in QGIS settings and is not an API key. The next model request asks for an explanation in the selected language. Text the model already wrote stays as it was.
- The plugin version is shown beside the language buttons and in Help. A top bar shows two steps: 1 Generate, 2 Run / Apply filter / Open tool.
- Stores a separate base URL, API key, and model name on each of the three tabs. **Save** and **Apply to all tabs** wait until URL and model are set; non-local services also need a key. When URL/model are missing, a three-step first-run guide appears.
- Prompt drafts and the last open tab are remembered in QGIS settings (never the API key).
- **Test connection** sends `GET /models` and, on success, fills the model list. If nothing arrives in 20 seconds, the timeout message explains when an internal service should stay on VPN.
- **Cancel** or `Esc` aborts the connection test and generation.
- Stores the key with `QgsAuthManager`. If encrypted storage is unavailable, it asks before writing the key into ordinary QGIS settings.
- Requires `https` except on localhost, and never turns SSL verification off.
- Shows a progress bar during the connection test and generation. It sweeps until the response size is known, then fills from the right by the bytes received. The status line also shows elapsed seconds.
- After a successful test or save, when both URL and model are present, the connection form collapses to the model, host, and an edit button. A saved connection opens that way. An error expands the form again.
- The Ollama and LM Studio buttons put a local URL in the form. They do not change a stored key until **Save** is clicked.
- **Generate** (`Ctrl+Enter`) sends the request only when a vector layer is chosen in that tab’s list, including Code. It times out after 90 seconds. Repeating the same failed prompt sends that error once.
- **History**, beside Run / Apply filter / Open tool, lists up to 12 earlier actions from that tab and restores the prompt and output. The API key is never stored.
- Sample buttons insert or replace ready requests.
- **Generate** is the primary action. **Run** / **Apply filter** / **Open tool** stay disabled until there is output.
- **Refine** becomes available after there is output. It asks for a short instruction, sends the original request and current output to the model, and does not run, filter, or open a tool.
- While generate, refine, connection test, or run is in progress, other tabs and buttons stay locked; only that operation’s Cancel stays available.
- On the Code tab, **Run** executes on the main thread after confirmation. The result dialog shows tables with RTL Persian headers and LTR Latin/numeric values, plus **Copy / TXT / HTML / CSV / Excel / PDF** (export is only there, not on the main dock). Numeric tables can also open bar/pie charts with unit abbreviations such as `ha` / `n` / `%`.
- On the Expression tab, **Apply filter** accepts provider SQL only and rejects Field Calculator geometry expressions such as `$geometry` or `area()`.
- Request context includes CRS, layer count, selected-feature count, and field names/types — never attribute values.
- On the Processing tab, only installed toolbox tools are suggested; the catalog is cached in-session. **Open tool** opens the official dialog and does not run the algorithm inside the plugin.
- On the main dock, **Copy** and **Clear** act on the current tab’s output.
- Status colors are clearer on light themes (info/progress panels, green success, red errors, blue model guides).

## What this version does not do

- Multi-turn chat history and Jalali helpers are not included yet. Short samples exist on each tab; there is no large template library. One previous error is sent only when the same request is repeated.
- Selecting features and adding a virtual field are not included yet.
- Replies are not read as a server-sent stream.
- The Processing tab does not execute algorithms itself.
- Code does not run on a worker thread; PyQGIS stays on the main thread.

## Requirements

- QGIS 3.40 or newer (the API was checked against QGIS 3.40.15)
- No extra Python packages

## Install

The plugin directory is:

`%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\geo_assistant`

Enable it in **Plugins → Manage and Install Plugins**. After editing files, run Plugin Reloader once. Close an older copy of the dock first if it is still open.

## Use

1. Open **Geo Assistant** and choose **فا** / **EN**.
2. Set a base URL ending at `/v1` (cloud example: `https://api.openai.com/v1`; local: Ollama / LM Studio or `http://127.0.0.1:11434/v1`).
3. Leave the key empty for local servers; enter a key for hosted APIs. **Test connection**, then **Save**. Use **Apply to all tabs** when one connection is enough.
4. Choose a vector layer in the current tab’s list.
5. Write a request or use a sample, then **Generate**.
6. After that: **Run** on Code (export from the result window if needed), **Apply filter** on Expression, or **Open tool** on Processing.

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

They cover text direction, mixed-line number isolation, URLs, code scanning, and reply parsing. These tests do not launch QGIS. The dock has not been clicked inside the QGIS window.

## Before publishing

See `docs/RELEASE.md`. Build a clean zip with `python scripts/build_plugin_zip.py`. The file lands in `qgis-upload/` and that folder stays out of git. Smoke-check under QGIS Python with `scripts/smoke_qgis.py`. `homepage` and `repository` in `metadata.txt` are `https://github.com/Mojtaba-App/geo_assistant`. `tracker` points at Issues. `LICENSE` is GPL-2.0.

## License

GPL-2.0-or-later, as stated in the Python file headers.

Author: program4dev — seyedmojtaba.abbasi@gmail.com
