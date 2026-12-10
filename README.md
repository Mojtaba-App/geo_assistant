# دستیار هوشمند مکانی (Geo Assistant)

افزونهٔ دوزبانهٔ QGIS برای اتصال به سرویس سازگار با OpenAI. تب‌های **کد**، **عبارت** و **پردازش** هر کدام مدل، نشانی و کلید خودشان را دارند.

نسخهٔ فعلی **0.10.3** است (انتشار عمومی؛ `experimental=False`).

## این نسخه چه می‌کند

- پنل را در سمت راست QGIS باز می‌کند. اگر پنل شناور باشد، اندازهٔ آن با فضای قابل‌استفادهٔ صفحه هماهنگ می‌شود تا زیر نوار وظیفهٔ ویندوز نرود. بخش اتصال و پیام وضعیت اسکرول دارند تا محتوای بلند، دکمه‌ها را نپوشاند.
- دکمهٔ **فا** یا **EN**، همراه با پرچم فشرده و صحیح (ایران و بریتانیا)، زبان دکمه‌ها، تب‌ها، نمونه‌ها، هشدارها، پنجره‌ها و راهنمای افزونه را همان لحظه عوض می‌کند. فارسی راست‌چین و انگلیسی چپ‌چین است. انتخاب در تنظیمات QGIS می‌ماند و کلید API نیست. توضیح مدل در درخواست بعدی به زبان انتخاب‌شده خواسته می‌شود. متنی که مدل قبلاً نوشته همان زبان خودش می‌ماند.
- در هر سه تب، جداگانه نشانی پایه، کلید API و نام مدل را نگه می‌دارد. **اعمال روی همهٔ تب‌ها** همان اتصال را روی هر سه تب ذخیره می‌کند. اگر هنوز نشانی/مدل نباشد، پیام راهنمای سه‌مرحله‌ای نشان داده می‌شود.
- پیش‌نویس درخواست هر تب و آخرین تب باز در تنظیمات QGIS می‌ماند (بدون کلید).
- **تست اتصال** به مسیر `/models` درخواست می‌فرستد و در صورت موفقیت نام مدل‌ها را در فهرست می‌گذارد. اگر ۲۰ ثانیه پاسخی نرسد، پیام تایم‌اوت می‌گوید برای سرویس داخلی چه وقت VPN را قطع کنید و چه وقت روشن نگه دارید.
- آزمایش و تولید را با **لغو** یا کلید `Esc` قطع می‌کند.
- کلید را با `QgsAuthManager` ذخیره می‌کند. اگر رمزنگاری در دسترس نباشد، قبل از نوشتن کلید در تنظیمات معمولی QGIS می‌پرسد.
- برای نشانی غیر از localhost فقط `https` را می‌پذیرد و بررسی SSL را خاموش نمی‌کند.
- هنگام تست اتصال و تولید، نوار پیشرفت نشان می‌دهد. تا وقتی اندازهٔ پاسخ معلوم نباشد نوار متحرک است؛ بعد از آن از راست به نسبت بایت‌های دریافت‌شده پر می‌شود. پیام وضعیت، ثانیهٔ سپری‌شده را هم نشان می‌دهد.
- پس از تست یا ذخیرهٔ موفق، اگر نشانی و مدل هر دو باشند، فرم اتصال جمع می‌شود و فقط نام مدل و میزبان با دکمهٔ «ویرایش اتصال» می‌ماند. باز کردن پنل با اتصال ذخیره‌شده هم همین حالت را نشان می‌دهد. خطا فرم را دوباره باز می‌کند.
- دکمه‌های Ollama و LM Studio فقط نشانی محلی را در فرم می‌گذارند. کلید ذخیره‌شده تا زدن «ذخیره» عوض نمی‌شود.
- **تولید** درخواست را به مدل همان تب می‌فرستد. میانبر `Ctrl+Enter` همین کار را می‌کند. اگر ۹۰ ثانیه پاسخ کامل نرسد، پیام تایم‌اوت تولید نشان داده می‌شود. اگر همان متن بعد از خطا دوباره فرستاده شود، متن همان خطا یک بار به مدل داده می‌شود. درخواست دیگر، یا لغو، این یادداشت را نمی‌فرستد.
- دکمه‌های نمونه متن آماده می‌گذارند و در صورت پر بودن کادر آن را جایگزین می‌کنند؛ بعد پیام «حالا تولید» می‌آید.
- **تولید** دکمهٔ اصلی است. **اجرا** / **اعمال فیلتر** / **باز کردن ابزار** تا وقتی خروجی نباشد غیرفعال می‌مانند.
- در تب کد، خروجی کد PyQGIS است. **اجرا** فقط پس از خلاصهٔ ریسک و تأیید شما روی نخ اصلی QGIS اجرا می‌شود: کار روی کپی داده، sandbox نبودن اسکن، و اینکه لغو وسط اجرا ممکن نیست. هشدار نحوی و ریسک هم نشان داده می‌شود.
- بلافاصله بعد از تأیید اجرا، پیام «در حال اجرای کد» و نوار پیشرفت و نشانگر انتظار ماوس می‌آید. چون اجرا روی نخ اصلی است، تا پایان کار QGIS ممکن است کمی مکث کند و Cancel/Esc کد را قطع نمی‌کند.
- برای نشانی ابری، راهنمای اتصال به سهمیه/هزینه اشاره می‌کند. درخواست تولید با سقف `max_tokens` فرستاده می‌شود و پاسخ خیلی بلند کوتاه می‌شود.
- نتیجهٔ اجرا در پنجرهٔ بزرگ‌تر با متن monospace باز می‌شود، قابل انتخاب و کپی است. خروجی کاملاً انگلیسی چپ‌چین است. خط مخلوط فارسی و عدد/واحد، پایهٔ راست‌چین دارد و بخش‌های عدد و لاتین جداگانه چپ‌چین می‌مانند تا ترتیب به‌هم نریزد.
- در تب عبارت، خروجی یک عبارت QGIS است. **اعمال فیلتر** آن را با `QgsExpression` بررسی می‌کند و فیلتر لایه را می‌گذارد. خروجی خالی فیلتر را برمی‌دارد. **برگشت فیلتر** فقط یک مرحله به عقب برمی‌گردد: همان فیلتری که این افزونه در همین نشست روی همان لایه گذاشته است. این حافظه با بستن QGIS از بین می‌رود. فیلتر لایه با SQL ارائه‌دهنده (مثل OGR) اعمال می‌شود؛ عبارت Field Calculator مثل `$geometry` لزوماً آنجا معتبر نیست.
- زمینهٔ درخواست شامل سامانهٔ مختصات پروژه، تعداد لایه‌ها، تعداد عوارض انتخاب‌شده، و نام و نوع فیلد است. مقدار عوارض فرستاده نمی‌شود. تب کد لایهٔ برداری فعال را می‌فرستد. تب عبارت و پردازش فقط لایهٔ انتخاب‌شده در فهرست همان تب را می‌فرستند.
- در تب پردازش، مدل از ابزارهای مرتبطِ نصب‌شده در جعبه‌ابزار Processing ترتیب مراحل را پیشنهاد می‌دهد؛ حداکثر ۴۰ شناسه، و اگر درخواست با هیچ ابزاری نخورد حداکثر ۱۲ ابزار `native`. شناسهٔ تازه ساخته نمی‌شود. ابزار مخفی، منسوخ و دارای پرچم خطر امنیتی در فهرست نمی‌آید. شناسه‌ای که در همین QGIS نباشد کنار گذاشته می‌شود. خروجی عنوان جعبه‌ابزار را کنار شناسه نشان می‌دهد. **باز کردن ابزار** پنجرهٔ رسمی همان شناسه را با پارامتر خالی باز می‌کند و الگوریتم را از داخل افزونه اجرا نمی‌کند.
- **کپی** خروجی را در حافظه می‌گذارد و **پاک کردن** درخواست و خروجی همان تب را خالی می‌کند.
- متن فارسی راست‌چین و متن انگلیسی چپ‌چین است. نشانی، کلید، نام مدل و کد چپ‌چین می‌مانند. پیام وضعیت مخلوط هم عدد و واحد انگلیسی را جدا نگه می‌دارد.
- پیام خطا قرمز است. ذخیره و تست موفق سبز است. راهنمای نهایی مدل آبی است تا از پیام خطا جدا دیده شود. پیام پایین را می‌شود انتخاب کرد؛ راست‌کلیک «کپی متن» یا `Ctrl+C` آن را کپی می‌کند. اگر چیزی انتخاب نشده باشد، `Ctrl+C` کل پیام را برمی‌دارد.
- دکمه‌ها آیکن و رنگ جدا دارند.
- تب **راهنما** مراحل کار را از پیکربندی و تست اتصال تا تولید، کپی، اجرا، فیلتر و Processing به‌صورت کوتاه و دوزبانه شرح می‌دهد.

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

1. از منو یا نوارابزار **دستیار مکانی** را باز کنید.
2. با **فا** یا **EN** زبان رابط را انتخاب کنید.
3. در تب **کد** نشانی را تا `/v1` وارد کنید. نمونه: `https://api.openai.com/v1`. برای سرور محلی دکمهٔ Ollama یا LM Studio را بزنید، یا `http://127.0.0.1:11434/v1` را بنویسید.
4. برای سرور محلی کلید را خالی بگذارید. برای سرویس ابری کلید را وارد کنید. زدن پیش‌تنظیم محلی، کلید ذخیره‌شده را پاک نمی‌کند.
5. **تست اتصال** را بزنید.
6. نام مدل را انتخاب یا تایپ کنید و **ذخیره** را بزنید.
7. همین کار را در تب **عبارت** و تب **پردازش** جداگانه انجام دهید. ذخیرهٔ یک تب، اتصال تب دیگر را عوض نمی‌کند.
8. درخواست را بنویسید و **تولید** را بزنید. بعد، در تب کد **اجرا**، در تب عبارت **اعمال فیلتر**، و در تب پردازش **باز کردن ابزار** را بزنید.
9. در اجرا، پس از تأیید، تا دیدن نتیجهٔ اجرا منتظر بمانید؛ نوار پیشرفت و پیام وضعیت نشان می‌دهد کار شروع شده است.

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

Version **0.10.3** is the public Plugin Manager release (`experimental=False`).

## What this version does

- Opens a dock on the right side of QGIS. A floating dock is sized to the usable screen area so it does not sit under the Windows taskbar. The connection block and status line scroll, so long text does not cover the buttons.
- **فا** and **EN**, each with a compact correct flag (Iran and UK), switch buttons, tabs, samples, warnings, dialogs, and plugin guidance immediately. Persian is right to left and English is left to right. The choice is stored in QGIS settings and is not an API key. The next model request asks for an explanation in the selected language. Text the model already wrote stays as it was.
- Stores a separate base URL, API key, and model name on each of the three tabs. **Apply to all tabs** saves the same connection on every work tab. When URL/model are missing, a three-step first-run guide appears.
- Prompt drafts and the last open tab are remembered in QGIS settings (never the API key).
- **Test connection** sends `GET /models` and, on success, fills the model list. If nothing arrives in 20 seconds, the timeout message explains when an internal service should stay on VPN.
- **Cancel** or `Esc` aborts the connection test and generation.
- Stores the key with `QgsAuthManager`. If encrypted storage is unavailable, it asks before writing the key into ordinary QGIS settings.
- Requires `https` except on localhost, and never turns SSL verification off.
- Shows a progress bar during the connection test and generation. It sweeps until the response size is known, then fills from the right by the bytes received. The status line also shows elapsed seconds.
- After a successful test or save, when both URL and model are present, the connection form collapses to the model, host, and an edit button. A saved connection opens that way. An error expands the form again.
- The Ollama and LM Studio buttons put a local URL in the form. They do not change a stored key until **Save** is clicked.
- **Generate** sends the request to that tab's model. `Ctrl+Enter` does the same. Generation times out after 90 seconds. Repeating the same text after a failure sends that error to the model once. A different request, or a cancellation, does not.
- Sample buttons insert a ready request and replace existing text; the status line then points to Generate.
- **Generate** is the primary action. **Run** / **Apply filter** / **Open tool** stay disabled until there is output.
- On the Code tab, **Run** executes on the QGIS main thread only after a risk summary and confirmation: work on a copy, the scan is not a sandbox, and Cancel cannot stop a run already in progress. Syntax and risk warnings appear first.
- Right after you confirm a run, the status line, progress bar, and wait cursor show that work started. QGIS may pause until the run finishes; Cancel or Esc cannot stop code mid-run.
- Cloud connection hints mention quota or billing. Generation requests send a `max_tokens` cap, and oversized replies are truncated.
- The run result opens in a larger dialog with monospace, selectable, copyable text. Pure English output stays left-aligned. Mixed Persian lines keep an RTL base, while numbers and Latin units stay left-to-right so their order does not scramble.
- On the Expression tab, **Apply filter** checks the expression with `QgsExpression` and sets the layer filter. An empty output removes the filter. **Undo filter** restores one previous subset: the one this plugin set on that layer during this QGIS session. That memory is cleared when QGIS closes. The layer filter uses provider SQL (for example OGR); a Field Calculator expression such as `$geometry` is not necessarily valid there.
- The request context includes the project CRS, layer count, selected-feature count, and field names and types. Feature values are never sent. The Code tab uses the active vector layer. The Expression and Processing tabs use only the layer selected in that tab.
- On the Processing tab, the model receives installed algorithms related to the request: at most 40, or at most 12 `native` tools when nothing matches. The plugin does not invent ids. Hidden, deprecated, and security-risk algorithms are left out. Unknown ids are dropped. The plan shows the toolbox title beside the id. **Open tool** opens the official dialog for that id with empty parameters and does not run the algorithm.
- **Copy** copies the output. **Clear** empties the request and the output of the current tab.
- Persian text is right-aligned and English text is left-aligned. URLs, keys, model names, and code stay left-to-right. Mixed status lines keep English numbers and units intact.
- Errors are red. A successful save or connection test is green. The model's final guide is blue so it is distinct from an error. The bottom message can be selected. Right-click **Copy text**, or press `Ctrl+C`. With no selection, `Ctrl+C` copies the whole message.
- Buttons have distinct icons and colors.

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

1. Open **Geo Assistant** from the menu or toolbar.
2. Choose **فا** or **EN** for the interface language.
3. On the **Code** tab, set a base URL that ends at `/v1`, such as `https://api.openai.com/v1`. For a local server, click Ollama or LM Studio, or enter `http://127.0.0.1:11434/v1`.
4. Leave the key empty for a local server. Enter a key for a hosted API. A local preset does not clear a stored key.
5. Click **Test connection**.
6. Pick or type a model name and click **Save**.
7. Repeat separately on the **Expression** and **Processing** tabs. Saving one tab does not change the others.
8. Write a request and click **Generate**. Then use **Run**, **Apply filter**, or **Open tool** on the matching tab.
9. After you confirm a run, wait for the result dialog; the progress bar and status line show that work has started.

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

They cover text direction, mixed-line number isolation, URLs, code scanning, and reply parsing. These tests do not launch QGIS. The dock has not been clicked inside the QGIS window.

## Before publishing

See `docs/RELEASE.md`. Build a clean zip with `python scripts/build_plugin_zip.py`. The file lands in `qgis-upload/` and that folder stays out of git. Smoke-check under QGIS Python with `scripts/smoke_qgis.py`. `homepage` and `repository` in `metadata.txt` are `https://github.com/Mojtaba-App/geo_assistant`. `tracker` points at Issues. `LICENSE` is GPL-2.0.

## License

GPL-2.0-or-later, as stated in the Python file headers.

Author: program4dev — seyedmojtaba.abbasi@gmail.com
