"""Interface copy for Persian and English.

The catalogs contain no secrets. ``text`` reads the active language at call
time, so a visible message can be rendered again after the user switches.
"""

_LANGUAGE = "fa"
_SETTINGS_KEY = "geo_assistant/ui_language"

# Each item is (Persian, English). Placeholders are identical in both.
_TEXT: dict[str, tuple[str, str]] = {
    "menu": ("دستیار مکانی", "Geo Assistant"),
    "heading": ("دستیار هوشمند مکانی", "Geo Assistant"),
    "language.fa": ("فارسی", "Persian"),
    "language.en": ("انگلیسی", "English"),
    "version.label": ("نسخه {version}", "Version {version}"),
    "version.tip": (
        "نسخهٔ افزونه از metadata.txt؛ برای پشتیبانی همین شماره را بگویید",
        "Plugin version from metadata.txt; quote this number when asking for support",
    ),
    "tab.code": ("کد", "Code"),
    "tab.expression": ("عبارت", "Expression"),
    "tab.processing": ("پردازش", "Processing"),
    "tab.code.tip": (
        "تولید کد PyQGIS با مدل همین تب",
        "Ask this tab's model for PyQGIS",
    ),
    "tab.expression.tip": (
        "تولید عبارت QGIS با مدل همین تب",
        "Ask this tab's model for a QGIS expression",
    ),
    "tab.processing.tip": (
        "پیشنهاد ابزار Processing و ترتیب مراحل با مدل همین تب",
        "Ask this tab's model for Processing tools and their order",
    ),
    "tab.help": ("راهنما", "Help"),
    "tab.help.tip": (
        "مراحل کار از اتصال و لایه تا تولید، فیلتر، اجرا، نمودار و خروجی پرونده",
        "Short clear steps from connection and layer through generate, filter, run, charts, and file export",
    ),
    "help.intro": (
        "راهنمای سریع استفاده",
        "Quick start guide",
    ),
    "help.start.title": ("۱) شروع", "1) Start"),
    "help.start.body": (
        "از منو یا نوارابزار «دستیار مکانی» را باز کنید.\n"
        "با دکمه‌های فا / EN زبان پنل را عوض کنید؛ انتخاب ذخیره می‌شود.\n"
        "سه تب کاری دارید: کد، عبارت، پردازش. هر تب می‌تواند اتصال خودش را داشته باشد.\n"
        "آخرین تب و پیش‌نویس درخواست در تنظیمات QGIS می‌ماند.",
        "Open Geo Assistant from the menu or toolbar.\n"
        "Use FA / EN to switch the panel language; the choice is saved.\n"
        "There are three work tabs: Code, Expression, and Processing. Each tab may keep its own model connection.\n"
        "The last tab and prompt drafts stay in QGIS settings.",
    ),
    "help.connect.title": ("۲) پیکربندی اتصال", "2) Configure the connection"),
    "help.connect.body": (
        "در تب موردنظر، نشانی پایه را تا /v1 وارد کنید.\n"
        "• نمونه ابری: https://api.openai.com/v1\n"
        "• برای سرور محلی دکمهٔ Ollama یا LM Studio را بزنید، یا خودتان http://127.0.0.1:…/v1 بنویسید.\n"
        "برای localhost کلید API می‌تواند خالی بماند. برای سرویس غیرمحلی فقط https پذیرفته می‌شود و کلید لازم است.\n"
        "نام مدل را بنویسید یا بعد از تست از فهرست انتخاب کنید.\n"
        "ذخیره را بزنید تا نشانی و مدل در تنظیمات QGIS بماند. کلید در صورت امکان در مدیر احراز هویت ذخیره می‌شود.\n"
        "اگر نشانی پایه یا نام مدل خالی باشد، یا برای سرویس غیرمحلی کلید نباشد، ذخیره و «اعمال روی همهٔ تب‌ها» انجام نمی‌شود و پیام همان مورد را می‌گوید.\n"
        "اگر همان اتصال برای هر سه تب کافی است و فرم کامل است، «اعمال روی همهٔ تب‌ها» را بزنید.",
        "In the tab you need, enter the base URL ending at /v1.\n"
        "• Cloud example: https://api.openai.com/v1\n"
        "• For a local server press Ollama or LM Studio, or type http://127.0.0.1:…/v1 yourself.\n"
        "On localhost the API key may stay empty. Non-local addresses must use https and need a key.\n"
        "Type a model name, or pick one from the list after a successful test.\n"
        "Press Save so the URL and model stay in QGIS settings. The key is stored in the auth manager when possible.\n"
        "If the base URL or model name is empty, or a non-local service has no key, Save and Apply to all tabs do not store anything and a message names the missing field.\n"
        "If one connection is enough for all three tabs and the form is complete, press Apply to all tabs.",
    ),
    "help.test.title": ("۳) تست اتصال", "3) Test the connection"),
    "help.test.body": (
        "تست اتصال را بزنید. درخواست به مسیر /models می‌رود و فهرست مدل‌ها پر می‌شود.\n"
        "اگر خطا دیدید، نشانی، شبکه، VPN و روشن بودن سرویس محلی را بررسی کنید.\n"
        "تا پایان تست، تب‌ها و دکمه‌های دیگر قفل‌اند؛ با لغو یا Esc می‌توانید قطع کنید.\n"
        "پس از تست یا ذخیرهٔ موفق، فرم اتصال جمع می‌شود؛ برای تغییر، «ویرایش اتصال» را بزنید.",
        "Press Test connection. A request goes to /models and fills the model list.\n"
        "If it fails, check the URL, network, VPN, and that a local service is running.\n"
        "While the test runs, other tabs and buttons stay locked; Cancel or Esc can stop it.\n"
        "After a successful test or save, the connection form collapses; use Edit connection to change it.",
    ),
    "help.ask.title": ("۴) نوشتن درخواست و نمونه", "4) Write a request and use samples"),
    "help.ask.body": (
        "درخواست را به زبان خودتان در کادر بنویسید.\n"
        "دکمه‌های نمونه متن آماده می‌گذارند؛ اگر کادر پر باشد جایگزین می‌شود.\n"
        "قبل از تولید، لایه لازم است: در هر سه تب لایه را از فهرست همان تب انتخاب کنید.\n"
        "دکمهٔ تاریخچه کنار اجرا / اعمال فیلتر / باز کردن ابزار، تا ۱۲ اقدام قبلی همان تب را نشان می‌دهد.\n"
        "با انتخاب یک مورد، درخواست و خروجی همان اقدام برمی‌گردد؛ تولید، اجرا، فیلتر یا باز کردن ابزار خودکار انجام نمی‌شود. کلید API در تاریخچه نیست.",
        "Write your request in the prompt box in your own words.\n"
        "Sample buttons insert a ready request; if the box already has text, they replace it.\n"
        "Before Generate, a layer is required: choose it from that tab’s layer list on Code, Expression, and Processing.\n"
        "History, beside Run / Apply filter / Open tool, lists up to 12 earlier actions from that tab.\n"
        "Choosing an item restores that prompt and output; it does not generate, run, filter, or open a tool. The API key is not stored in history.",
    ),
    "help.generate.title": ("۵) تولید", "5) Generate"),
    "help.generate.body": (
        "تولید را بزنید یا Ctrl+Enter.\n"
        "نوار بالا دو مرحله را نشان می‌دهد: ۱ تولید، ۲ اجرا / اعمال فیلتر / باز کردن ابزار. بعد از تولید عدد ۱ سبز می‌شود؛ بعد از مرحلهٔ دوم عدد ۲ هم سبز می‌شود.\n"
        "اگر خروجی نیاز به تغییر دارد، اصلاح را بزنید و بگویید چه عوض شود. مدل درخواست اصلی و خروجی فعلی را می‌بیند. اصلاح خودش اجرا، فیلتر یا باز کردن ابزار را انجام نمی‌دهد.\n"
        "اگر کادر اصلاح خالی باشد، پنجره بسته نمی‌شود و پیام می‌گوید توضیح را بنویسید.\n"
        "بدون لایهٔ برداری درخواست به مدل فرستاده نمی‌شود و پیام روشن نشان داده می‌شود.\n"
        "پاسخ در کادر خروجی همان تب می‌آید. تولید دکمهٔ اصلی است؛ اجرا / اعمال فیلتر / باز کردن ابزار تا داشتن خروجی غیرفعال‌اند.\n"
        "تا وقتی تولید، اصلاح، تست اتصال یا اجرا در جریان است، تب‌ها و دکمه‌های دیگر قفل‌اند؛ فقط لغو همان کار فعال می‌ماند.\n"
        "برای نشانی ابری، تولید ممکن است هزینه یا سهمیه داشته باشد و پاسخ سقف توکن دارد.",
        "Press Generate or Ctrl+Enter.\n"
        "The top bar shows two steps: 1 Generate, 2 Run / Apply filter / Open tool. After Generate, 1 turns green; after the second step, 2 turns green too.\n"
        "If the output needs a change, press Refine and say what to change. The model sees the original request and the current output. Refine does not run, filter, or open a tool.\n"
        "If the Refine box is empty, the window stays open and a message asks for the instruction.\n"
        "Without a vector layer the request is not sent, and a clear message appears.\n"
        "The reply appears in that tab’s output. Generate is the primary action; Run / Apply filter / Open tool stay disabled until there is output.\n"
        "While generate, refine, connection test, or run is in progress, other tabs and buttons stay locked; only that operation’s Cancel stays available.\n"
        "Cloud URLs may use quota or billing, and replies are capped by a token limit.",
    ),
    "help.output.title": ("۶) خروجی، کپی و پاک کردن", "6) Output, copy, and clear"),
    "help.output.body": (
        "خروجی را بخوانید. اگر باید عوض شود، اصلاح را بزنید یا متن را دستی ویرایش کنید.\n"
        "در پنل اصلی، کپی متن را در حافظه می‌گذارد و پاک کردن درخواست و خروجی همان تب را خالی می‌کند.\n"
        "ذخیرهٔ پرونده (Copy / TXT / HTML / CSV / Excel / PDF) فقط در پنجرهٔ نتیجهٔ اجرای تب کد است، نه در پنل اصلی.\n"
        "اگر خروجی جدول عددی باشد، آیکون نمودار میله‌ای فقط در همان پنجره ظاهر می‌شود. آیکون نمودار دایره‌ای فقط وقتی دست‌کم دو مقدار باشد و همه مثبت باشند دیده می‌شود.\n"
        "اگر واحد تشخیص داده شود (مثل ha، m²، n یا %)، کنار عدد می‌آید و معنی اختصار زیر نمودار نوشته می‌شود. ذخیرهٔ PNG همان نمودار با واحد و راهنما است.\n"
        "پیام وضعیت پایین پنل را می‌توانید انتخاب و کپی کنید (راست‌کلیک یا Ctrl+C).",
        "Review the output. If it should change, press Refine or edit the text yourself.\n"
        "On the main dock, Copy puts text on the clipboard and Clear empties that tab’s prompt and output.\n"
        "File export (Copy / TXT / HTML / CSV / Excel / PDF) is only in the Code tab’s run-result window, not on the main dock.\n"
        "When the output is a numeric table, a bar-chart icon appears in that same window only. The pie-chart icon appears only when there are at least two values and all of them are positive.\n"
        "When a unit is detected (such as ha, m², n, or %), it is shown beside each number and the abbreviation meaning is written under the chart. Save PNG keeps the same chart, unit, and key.\n"
        "You can select and copy the status line at the bottom (right-click or Ctrl+C).",
    ),
    "help.code.title": ("۷) تب کد → اجرا", "7) Code tab → Run"),
    "help.code.body": (
        "اجرا کد خروجی را پس از خلاصهٔ ریسک و تأیید شما روی نخ اصلی QGIS اجرا می‌کند.\n"
        "• روی کپی داده کار کنید؛ اسکن امنیتی جعبهٔ شنی نیست.\n"
        "• بعد از شروع اجرا، Cancel/Esc آن را قطع نمی‌کند.\n"
        "نتیجه در پنجرهٔ بزرگ با فونت محلی Vazirmatn باز می‌شود. جدول‌ها با عنوان فارسی راست‌چین و مقادیر لاتین/عددی چپ‌چین دیده می‌شوند.\n"
        "در همان پنجره می‌توانید Copy، TXT، HTML، CSV، Excel یا PDF بگیرید؛ برای جدول عددی، آیکون نمودار میله‌ای/دایره‌ای، واحد کنار عدد، راهنمای اختصار و ذخیره PNG هم هست.",
        "Run executes the output code on QGIS’s main thread after a risk summary and your confirmation.\n"
        "• Work on a copy of your data; the scan is not a sandbox.\n"
        "• After a run starts, Cancel/Esc cannot stop it.\n"
        "The result opens in a larger window using the local Vazirmatn font. Tables show Persian headers right-aligned and Latin/numeric values left-aligned.\n"
        "In that window you can use Copy, TXT, HTML, CSV, Excel, or PDF; for numeric tables, bar/pie chart icons, units beside values, the abbreviation key, and PNG save are available too.",
    ),
    "help.expression.title": ("۸) تب عبارت → فیلتر", "8) Expression tab → Filter"),
    "help.expression.body": (
        "اعمال فیلتر، شرط را به‌عنوان فیلتر لایه (SQL ارائه‌دهنده مثل OGR) می‌گذارد؛ نه Field Calculator.\n"
        "عبارت‌هایی با $geometry یا area()/transform() قبل از اعمال رد می‌شوند و پیام راهنما می‌آید؛ برای محاسبه از تب کد یا Field Calculator استفاده کنید.\n"
        "خروجی خالی فیلتر را برمی‌دارد. برگشت فیلتر فقط یک مرحله در همین نشست است.",
        "Apply filter sets a layer subset (provider SQL such as OGR), not a Field Calculator expression.\n"
        "Expressions with $geometry or area()/transform() are rejected before apply, with a clear message; use the Code tab or Field Calculator for calculations.\n"
        "Empty output removes the filter. Undo filter restores only one previous step in this session.",
    ),
    "help.processing.title": ("۹) تب پردازش → باز کردن ابزار", "9) Processing tab → Open tool"),
    "help.processing.body": (
        "مدل فقط از ابزارهای نصب‌شدهٔ جعبه‌ابزار پیشنهاد می‌دهد؛ شناسهٔ تازه نمی‌سازد.\n"
        "فهرست ابزارها بین درخواست‌های همان نشست کش می‌شود تا تولید و اصلاح سریع‌تر بماند.\n"
        "باز کردن ابزار، پنجرهٔ رسمی Processing را باز می‌کند و الگوریتم را از داخل افزونه اجرا نمی‌کند.\n"
        "پارامترها را خودتان در همان پنجره پر کنید و اجرا کنید.",
        "The model only suggests installed toolbox tools; it does not invent new ids.\n"
        "The toolbox listing is cached between model requests in the same session for speed.\n"
        "Open tool opens the official Processing dialog and does not run the algorithm inside the plugin.\n"
        "Fill parameters in that dialog and run them yourself.",
    ),
    "help.safety.title": ("۱۰) نکات ایمنی", "10) Safety notes"),
    "help.safety.body": (
        "کلید API را در چت عمومی یا فایل پروژه نگذارید.\n"
        "کد تولیدشده را قبل از اجرا بخوانید.\n"
        "نشانی غیرمحلی باید https باشد؛ بررسی SSL خاموش نمی‌شود.\n"
        "تا پایان یک عملیات، تب‌های دیگر قفل می‌مانند تا کار نیمه‌کاره یا دوباره‌کاری پیش نیاید.\n"
        "این افزونه جایگزین پشتیبان‌گیری و بازبینی انسانی نیست.",
        "Do not put an API key in public chat or project files.\n"
        "Read generated code before you run it.\n"
        "Non-local URLs must be https; SSL checks stay on.\n"
        "While one operation runs, other tabs stay locked to avoid half-finished or conflicting work.\n"
        "This plugin does not replace backups or human review.",
    ),
    "title.code": ("اتصال مدل کد", "Code model"),
    "title.expression": ("اتصال مدل عبارت", "Expression model"),
    "title.processing": ("اتصال مدل پردازش", "Processing model"),
    "field.url": ("نشانی پایه:", "Base URL:"),
    "field.key": ("کلید API:", "API key:"),
    "field.model": ("نام مدل:", "Model:"),
    "field.layer": ("لایه:", "Layer:"),
    "hint.url": (
        "نشانی سرویس سازگار با OpenAI، معمولاً تا /v1",
        "OpenAI-compatible URL, usually ending at /v1",
    ),
    "hint.key": (
        "برای Ollama و LM Studio روی localhost خالی بماند",
        "Leave empty for Ollama or LM Studio on localhost",
    ),
    "hint.model": (
        "پس از تست موفق، فهرست مدل‌ها پر می‌شود. نام را هم می‌توانید بنویسید.",
        "A successful test fills the list. You can also type a name.",
    ),
    "hint.local": (
        "برای سرور محلی کلید می‌تواند خالی باشد. نشانی سرورهای دیگر باید https باشد.",
        "A local server may use an empty key. Every other address must be https.",
    ),
    "hint.cloud": (
        "این نشانی ابری است. تولید یا اصلاح از سهمیه یا هزینهٔ همان سرویس کم می‌کند؛ پاسخ با سقف توکن محدود می‌شود.",
        "This is a cloud address. Generate or Refine uses that service's quota or billing; replies are capped by a token limit.",
    ),
    "chat.truncated": (
        "پاسخ مدل خیلی بلند بود و کوتاه شد.",
        "The model reply was too long and was truncated.",
    ),
    "hint.code": (
        "درخواست خود را بنویسید… مثلاً: مساحت هر عارضه را محاسبه کن",
        "Write a request… for example: calculate each feature's area",
    ),
    "hint.expression": (
        "شرط فیلتر لایه را بنویسید… مثلاً: عوارض با جمعیت بیش از ۱۰۰۰",
        "Write a layer-filter condition… for example: features with population over 1000",
    ),
    "hint.processing": (
        "تحلیل را بنویسید… مثلاً: نقاط داخل محدوده و فاصله تا نزدیک‌ترین راه",
        "Describe the analysis… for example: points inside an area and distance to the nearest road",
    ),
    "button.generate": ("تولید", "Generate"),
    "button.refine": ("اصلاح", "Refine"),
    "step.tip": (
        "مرحله ۱ {first}، مرحله ۲ {second}",
        "Step 1 {first}, step 2 {second}",
    ),
    "button.cancel": ("لغو", "Cancel"),
    "button.run": ("اجرا", "Run"),
    "button.filter": ("اعمال فیلتر", "Apply filter"),
    "button.undo": ("برگشت فیلتر", "Undo filter"),
    "button.history": ("تاریخچه", "History"),
    "button.open": ("باز کردن ابزار", "Open tool"),
    "button.copy": ("کپی", "Copy"),
    "button.clear": ("پاک کردن", "Clear"),
    "export.copy": ("Copy", "Copy"),
    "export.txt": ("TXT", "TXT"),
    "export.html": ("HTML", "HTML"),
    "export.csv": ("CSV", "CSV"),
    "export.xlsx": ("Excel", "Excel"),
    "export.pdf": ("PDF", "PDF"),
    "export.dialog_title": ("ذخیرهٔ خروجی", "Save output"),
    "export.html_title": ("خروجی دستیار مکانی", "Geo Assistant output"),
    "export.saved": ("خروجی ذخیره شد.", "Output saved."),
    "export.canceled": ("ذخیره لغو شد.", "Save canceled."),
    "export.write_failed": (
        "ذخیرهٔ فایل ممکن نشد. مسیر یا مجوز را بررسی کنید.",
        "Could not save the file. Check the path or permissions.",
    ),
    "export.unsupported": ("این قالب پشتیبانی نمی‌شود.", "This format is not supported."),
    "export.pdf_unavailable": (
        "ساخت PDF در این QGIS در دسترس نیست.",
        "PDF export is not available in this QGIS.",
    ),
    "tip.export.copy": (
        "متن خروجی را در حافظه کپی می‌کند",
        "Copies the output text to the clipboard",
    ),
    "tip.export.txt": ("خروجی را به‌صورت متن ساده ذخیره می‌کند", "Saves the output as plain text"),
    "tip.export.html": (
        "خروجی را با جدول و جهت متن درست به‌صورت HTML ذخیره می‌کند",
        "Saves the output as HTML with table layout and correct text direction",
    ),
    "tip.export.csv": ("خروجی جدولی را به‌صورت CSV ذخیره می‌کند", "Saves tabular output as CSV"),
    "tip.export.xlsx": (
        "خروجی را در پروندهٔ Excel (.xlsx) ذخیره می‌کند",
        "Saves the output as an Excel (.xlsx) file",
    ),
    "tip.export.pdf": (
        "خروجی را با پشتیبانی فارسی به‌صورت PDF ذخیره می‌کند",
        "Saves the output as a PDF with Persian support",
    ),
    "chart.bar": ("نمودار میله‌ای", "Bar chart"),
    "chart.pie": ("نمودار دایره‌ای", "Pie chart"),
    "chart.bar_title": ("نمودار میله‌ای", "Bar chart"),
    "chart.pie_title": ("نمودار دایره‌ای", "Pie chart"),
    "chart.dialog_title": ("نمودار خروجی", "Output chart"),
    "chart.save_png": ("ذخیره PNG", "Save PNG"),
    "chart.save_dialog_title": ("ذخیرهٔ نمودار", "Save chart"),
    "chart.saved": ("نمودار به‌صورت PNG ذخیره شد.", "Chart saved as PNG."),
    "chart.unavailable": (
        "برای این خروجی دادهٔ عددی مناسب نمودار نیست.",
        "This output has no numeric data suitable for a chart.",
    ),
    "chart.pie_requires_positive": (
        "نمودار دایره‌ای فقط برای مقادیر مثبت است.",
        "Pie charts need positive values only.",
    ),
    "chart.truncated": (
        "فقط بزرگ‌ترین مقادیر نمایش داده شده‌اند.",
        "Only the largest values are shown.",
    ),
    "tip.chart.bar": (
        "نمودار میله‌ای از جدول عددی خروجی (با واحد، در صورت تشخیص)",
        "Bar chart from numeric tabular output (with unit when detected)",
    ),
    "tip.chart.pie": (
        "نمودار دایره‌ای از مقادیر مثبت (با واحد، در صورت تشخیص)",
        "Pie chart from positive values (with unit when detected)",
    ),
    "tip.chart.save_png": (
        "تصویر نمودار را به‌صورت PNG ذخیره می‌کند",
        "Saves the chart image as PNG",
    ),
    "chart.unit.ha": ("ha", "ha"),
    "chart.unit.m2": ("m²", "m²"),
    "chart.unit.km2": ("km²", "km²"),
    "chart.unit.m": ("m", "m"),
    "chart.unit.km": ("km", "km"),
    "chart.unit.pct": ("%", "%"),
    "chart.unit.count": ("n", "n"),
    "chart.unit.legend.ha": ("ha = هکتار", "ha = hectare"),
    "chart.unit.legend.count": ("n = تعداد", "n = count"),
    "chart.unit.legend.m2": ("m² = مترمربع", "m² = sq m"),
    "chart.unit.legend.km2": ("km² = کیلومتر²", "km² = sq km"),
    "chart.unit.legend.m": ("m = متر", "m = metre"),
    "chart.unit.legend.km": ("km = کیلومتر", "km = kilometre"),
    "chart.unit.legend.pct": ("% = درصد", "% = percent"),
    "chart.unit.legend": (
        "ha = هکتار · n = تعداد · m² = مترمربع · km² = کیلومتر² · % = درصد",
        "ha = hectare · n = count · m² = sq m · km² = sq km · % = percent",
    ),
    "button.save": ("ذخیره", "Save"),
    "button.apply_all": ("اعمال روی همهٔ تب‌ها", "Apply to all tabs"),
    "button.test": ("تست اتصال", "Test connection"),
    "button.edit": ("ویرایش اتصال", "Edit connection"),
    "button.open_short": ("باز کردن", "Open"),
    "button.dismiss": ("انصراف", "Cancel"),
    "tip.generate": (
        "درخواست را با مدل همین تب می‌فرستد. میانبر Ctrl+Enter",
        "Sends the request to this tab's model. Shortcut: Ctrl+Enter",
    ),
    "tip.refine": (
        "خروجی فعلی را با یک توضیح کوتاه بهتر می‌کند. خودش اجرا، فیلتر یا باز کردن ابزار را انجام نمی‌دهد.",
        "Revises the current output with a short instruction. It does not run, filter, or open a tool.",
    ),
    "dialog.refine.title": ("اصلاح خروجی", "Refine output"),
    "dialog.refine.body": (
        "بنویسید چه چیزی در خروجی فعلی باید عوض شود. درخواست اصلی و خروجی فعلی برای مدل فرستاده می‌شود.",
        "Write what should change in the current output. The original request and current output are sent to the model.",
    ),
    "dialog.refine.hint": (
        "مثلاً: خطا را درست کن و از لایهٔ فعال استفاده کن",
        "For example: fix the error and use the active layer",
    ),
    "dialog.refine.need_text": (
        "توضیح اصلاح را بنویسید. تا وقتی متن خالی است پنجره باز می‌ماند.",
        "Write a revision instruction. The window stays open while the text is empty.",
    ),
    "tip.run": (
        "کد خروجی را پس از تأیید شما اجرا می‌کند. این بررسی جعبهٔ امن نیست.",
        "Runs the code after you confirm. This check is not a sandbox.",
    ),
    "tip.filter": (
        "شرط فیلتر لایه (SQL ارائه‌دهنده) را اعمال می‌کند؛ محاسبهٔ هندسی Field Calculator اینجا نیست. متن خالی فیلتر را برمی‌دارد.",
        "Applies a layer subset (provider SQL), not a Field Calculator geometry expression. Empty text removes the filter.",
    ),
    "tip.open": (
        "پنجرهٔ رسمی همان ابزار را باز می‌کند. الگوریتم اینجا اجرا نمی‌شود.",
        "Opens the official tool dialog. The algorithm is not run here.",
    ),
    "tip.history": (
        "اقدامات قبلی همین تب را نشان می‌دهد تا دوباره به کادر درخواست و خروجی برگردند",
        "Shows earlier actions from this tab so you can restore the prompt and output",
    ),
    "history.empty": ("هنوز اقدامی در تاریخچه نیست.", "No actions in history yet."),
    "history.restored": (
        "اقدام قبلی به درخواست و خروجی برگشت.",
        "The earlier action was restored to the prompt and output.",
    ),
    "tip.undo": (
        "آخرین فیلتری که همین افزونه روی این لایه گذاشت برمی‌گردد",
        "Restores the last filter this plugin set on this layer",
    ),
    "tip.copy": ("متن خروجی را در حافظه کپی می‌کند", "Copies the output"),
    "tip.clear": (
        "درخواست و خروجی همین تب را پاک می‌کند",
        "Clears this tab's request and output",
    ),
    "tip.save": (
        "نشانی، کلید و نام مدل همین تب ذخیره می‌شود",
        "Saves this tab's URL, key, and model",
    ),
    "tip.apply_all": (
        "همین نشانی، کلید و مدل روی تب‌های کد، عبارت و پردازش ذخیره می‌شود",
        "Saves this URL, key, and model on the Code, Expression, and Processing tabs",
    ),
    "tip.test": (
        "درخواست به مسیر models فرستاده می‌شود و کدی اجرا نمی‌شود",
        "Sends a request to /models and does not run any code",
    ),
    "tip.edit": (
        "نشانی، کلید و مدل دوباره نشان داده می‌شود",
        "Shows the URL, key, and model again",
    ),
    "tip.preset": (
        "نشانی {url} در فرم گذاشته می‌شود. کلید ذخیره‌شده تا دکمهٔ ذخیره پاک نمی‌شود.",
        "Puts {url} in the form. The stored key stays until you click Save.",
    ),
    "sample.area": ("مساحت", "Area"),
    "sample.area.text": (
        "مساحت هر عارضه را محاسبه کن و چاپ کن",
        "Calculate each feature's area and print it",
    ),
    "sample.copy": ("کپی لایه", "Copy layer"),
    "sample.copy.text": (
        "لایه فعال را در یک لایه حافظه موقت کپی کن",
        "Copy the active layer into a temporary memory layer",
    ),
    "sample.fields": ("فیلدها", "Fields"),
    "sample.fields.text": (
        "نام و نوع فیلدهای لایه فعال را فهرست کن",
        "List the active layer's field names and types",
    ),
    "sample.population": ("جمعیت", "Population"),
    "sample.population.text": (
        "عوارض با جمعیت بیش از ۱۰۰۰",
        "Features with population over 1000",
    ),
    "sample.hectare": ("مساحت فیلد", "Area field"),
    "sample.hectare.text": (
        "عوارضی که مقدار فیلد مساحت‌شان از ۱۰۰۰ بیشتر است را فیلتر کن",
        "Filter features whose area attribute is greater than 1000",
    ),
    "sample.selected": ("انتخاب‌شده", "Selected"),
    "sample.selected.text": (
        "فقط عوارض انتخاب‌شده را نگه دار",
        "Keep only the selected features",
    ),
    "sample.buffer": ("حریم", "Buffer"),
    "sample.buffer.text": (
        "دور عوارض یک حریم بساز",
        "Build a buffer around the features",
    ),
    "sample.distance": ("فاصله", "Distance"),
    "sample.distance.text": (
        "نقاط داخل محدوده و فاصله تا نزدیک‌ترین راه",
        "Points inside an area and the distance to the nearest road",
    ),
    "sample.clip": ("برش", "Clip"),
    "sample.clip.text": (
        "لایه را با محدودهٔ لایهٔ دیگر ببر",
        "Clip the layer with another layer's boundary",
    ),
    "status.ready": ("آماده", "Ready"),
    "status.first_run": (
        "۱) نشانی و مدل را بگذارید ۲) تست یا ذخیره ۳) درخواست بنویسید و تولید را بزنید. برای یک اتصال مشترک از «اعمال روی همهٔ تب‌ها» استفاده کنید.",
        "1) Enter URL and model 2) Test or Save 3) Write a request and press Generate. Use Apply to all tabs for one shared connection.",
    ),
    "status.need_prompt": (
        "متن درخواست را بنویسید، بعد تولید را بزنید.",
        "Write a request, then press Generate.",
    ),
    "status.need_connection": (
        "نشانی و نام مدل همین تب را وارد کنید، بعد تست یا ذخیره را بزنید.",
        "Enter this tab's URL and model, then press Test or Save.",
    ),
    "status.need_layer": (
        "برای تولید یا اصلاح، یک لایهٔ برداری در فهرست همین تب انتخاب کنید. بدون لایه درخواست به مدل فرستاده نمی‌شود.",
        "To generate or refine, choose a vector layer in this tab’s list. Without a layer, the request is not sent.",
    ),
    "status.need_active_layer": (
        "برای تولید یا اصلاح، یک لایهٔ برداری در فهرست تب کد انتخاب کنید. بدون لایه درخواست به مدل فرستاده نمی‌شود.",
        "To generate or refine, choose a vector layer in the Code tab list. Without a layer, the request is not sent.",
    ),
    "status.busy_locked": (
        "یک عملیات در حال انجام است. تا پایان یا لغو، تب‌ها و دکمه‌های دیگر قفل‌اند.",
        "An operation is in progress. Other tabs and buttons stay locked until it finishes or is canceled.",
    ),
    "status.no_processing": (
        "Processing در این QGIS در دسترس نیست.",
        "Processing is not available in this QGIS.",
    ),
    "status.sample_applied": (
        "نمونه در کادر درخواست قرار گرفت. حالا تولید را بزنید.",
        "Sample placed in the request box. Press Generate next.",
    ),
    "status.nothing_to_copy": ("چیزی برای کپی نیست.", "There is nothing to copy."),
    "status.copied": ("خروجی در حافظه کپی شد.", "Output copied."),
    "status.cleared": ("درخواست و خروجی پاک شد.", "Request and output cleared."),
    "status.copy_menu": ("کپی متن", "Copy text"),
    "status.need_code": (
        "ابتدا کد را تولید کنید یا در کادر خروجی بنویسید.",
        "Generate the code first, or type it in the output box.",
    ),
    "status.need_output": (
        "اول خروجی بسازید؛ بعد این دکمه فعال می‌شود.",
        "Create output first; then this button becomes available.",
    ),
    "status.need_refine": (
        "توضیح اصلاح را بنویسید.",
        "Write a revision instruction.",
    ),
    "status.need_refine_prompt": (
        "درخواست اصلی همین خروجی را در کادر بنویسید، بعد اصلاح را بزنید.",
        "Write the original request for this output, then press Refine.",
    ),
    "status.run_canceled": ("اجرا انجام نشد.", "The run did not start."),
    "status.generate_canceled": ("تولید لغو شد.", "Generation canceled."),
    "status.refine_canceled": ("اصلاح لغو شد.", "Refine canceled."),
    "status.code_ready": (
        "کد آماده است. یک‌بار بخوانید و بعد اجرا را بزنید.",
        "The code is ready. Read it once, then click Run.",
    ),
    "status.expression_ready": (
        "شرط فیلتر آماده است. لایه را بررسی کنید؛ این فیلتر SQL ارائه‌دهنده است نه Field Calculator.",
        "The filter condition is ready. Check the layer; this is provider SQL, not Field Calculator.",
    ),
    "status.no_tool": (
        "ابزار معتبری در پاسخ مدل نبود. درخواست را دقیق‌تر بنویسید.",
        "The reply had no usable tool. Make the request more specific.",
    ),
    "status.no_tool_saved": (
        "ابزار معتبری در پاسخ مدل نبود.",
        "The reply had no usable tool.",
    ),
    "status.plan_ready": (
        "ترتیب ابزارها آماده است. باز کردن ابزار، الگوریتم را اجرا نمی‌کند.",
        "The tool order is ready. Opening a tool does not run it.",
    ),
    "status.plan_rejected": (
        "{note} این شناسه‌ها در جعبه‌ابزار نیست: {ids}",
        "{note} These ids are not in the toolbox: {ids}",
    ),
    "status.no_tool_output": (
        "ابزار معتبری در خروجی نیست.",
        "The output has no usable tool.",
    ),
    "status.open_canceled": (
        "باز کردن ابزار لغو شد.",
        "Opening the tool was canceled.",
    ),
    "dialog.run.title": ("اجرای کد", "Run code"),
    "dialog.run.body": (
        "این کد روی همین پروژهٔ باز و روی نخ اصلی QGIS اجرا می‌شود.",
        "This code will run on the open project, on the QGIS main thread.",
    ),
    "dialog.run.risk_copy": (
        "اگر داده مهم است، فقط روی یک کپی از لایه یا پروژه کار کنید.",
        "If the data matters, work only on a copy of the layer or project.",
    ),
    "dialog.run.risk_scan": (
        "بررسی افزونه فقط هشدار می‌دهد و جعبهٔ امن نیست؛ جلوی هر خطری را نمی‌گیرد.",
        "The plugin only warns you. It is not a sandbox and does not block every risk.",
    ),
    "dialog.run.risk_cancel": (
        "بعد از شروع اجرا، لغو یا Esc کد را متوقف نمی‌کند تا کار تمام شود.",
        "After the run starts, Cancel or Esc cannot stop the code until it finishes.",
    ),
    "dialog.run.warnings": (
        "پیش از اجرا این نکات را ببینید:",
        "Check these points before you run:",
    ),
    "dialog.run.risks": (
        "خلاصهٔ ریسک:",
        "Risk summary:",
    ),
    "dialog.run.accept": ("اجرا کن", "Run now"),
    "dialog.result.title": ("نتیجهٔ اجرا", "Run result"),
    "dialog.result.ok": ("اجرا بدون خطا تمام شد.", "The run finished without errors."),
    "dialog.result.failed": (
        "اجرا متوقف شد. جزئیات را در کادر زیر ببینید.",
        "The run stopped. See the details in the box below.",
    ),
    "dialog.result.copy": ("کپی خروجی", "Copy output"),
    "dialog.result.copied": ("خروجی کپی شد.", "Output copied."),
    "dialog.result.close": ("بستن", "Close"),
    "dialog.result.output": ("خروجی اجرا:", "Run output:"),
    "dialog.tool.title": ("باز کردن ابزار", "Open tool"),
    "dialog.tool.body": (
        "یکی از مراحل را انتخاب کنید. ابزار تا تأیید شما در پنجرهٔ رسمی اجرا نمی‌شود.",
        "Choose one step. The tool runs only if you confirm it in the official dialog.",
    ),
    "dialog.key.title": ("ذخیرهٔ کلید", "Save key"),
    "dialog.key.body": (
        "ذخیرهٔ رمزنگاری‌شده در دسترس نیست یا رمز اصلی تأیید نشد. کلید در تنظیمات معمولی QGIS ذخیره شود؟ این روش امنیت کمتری دارد.",
        "Encrypted storage is unavailable or the master password was not confirmed. Save the key in ordinary QGIS settings? That is less secure.",
    ),
    "dialog.key.save": ("ذخیره در تنظیمات", "Save in settings"),
    "dialog.key.skip": ("کلید ذخیره نشود", "Do not save the key"),
    "run.silent": (
        "اجرا تمام شد و چیزی چاپ نشد.",
        "The run finished and printed nothing.",
    ),
    "filter.need_layer": ("یک لایهٔ برداری انتخاب کنید.", "Choose a vector layer."),
    "filter.cleared": ("فیلتر لایه برداشته شد.", "The layer filter was removed."),
    "filter.clear_failed": (
        "برداشتن فیلتر ممکن نشد.",
        "The filter could not be removed.",
    ),
    "filter.invalid": (
        "عبارت نامعتبر است.{detail}",
        "The expression is invalid.{detail}",
    ),
    "filter.rejected": (
        "لایه این فیلتر را نپذیرفت. برای لایه‌های OGR فقط شرط SQL ارائه‌دهنده معتبر است.",
        "The layer did not accept this filter. For OGR layers only provider SQL conditions are valid.",
    ),
    "filter.not_subset": (
        "این عبارت برای Field Calculator است، نه فیلتر لایه. فیلتر لایه فقط شرط سازگار با SQL ارائه‌دهنده را می‌پذیرد. برای مساحت یا هندسه از تب کد یا Field Calculator استفاده کنید.",
        "This is a Field Calculator expression, not a layer filter. Layer filters only accept provider SQL conditions. For area or geometry, use the Code tab or Field Calculator.",
    ),
    "filter.applied": (
        "فیلتر روی لایه اعمال شد.",
        "The filter was applied to the layer.",
    ),
    "filter.none": (
        "فیلتر قبلی برای این لایه ذخیره نشده است.",
        "No previous filter is stored for this layer.",
    ),
    "filter.restored": (
        "فیلتر قبلی برگردانده شد.",
        "The previous filter was restored.",
    ),
    "filter.restore_failed": (
        "برگرداندن فیلتر ممکن نشد.",
        "The previous filter could not be restored.",
    ),
    "tool.unavailable": (
        "این ابزار در جعبه‌ابزار Processing نصب نیست یا قابل پیشنهاد نیست.",
        "This tool is not installed in the Processing toolbox, or it cannot be suggested.",
    ),
    "tool.not_loaded": (
        "افزونهٔ Processing بارگذاری نشده است.",
        "The Processing plugin is not loaded.",
    ),
    "tool.dialog_failed": ("پنجرهٔ ابزار باز نشد.", "The tool dialog did not open."),
    "tool.dialog_closed": (
        "پنجرهٔ ابزار بسته شد. اجرا فقط اگر خودتان در آن پنجره تأیید کرده باشید انجام شده است.",
        "The tool dialog closed. It ran only if you confirmed it there.",
    ),
    "key.not_saved": (
        "کلید ذخیره نشد. نشانی و نام مدل ذخیره شد.",
        "The key was not saved. The URL and model name were saved.",
    ),
    "key.saved_plain": (
        "رمزنگاری در دسترس نبود؛ کلید در تنظیمات QGIS ذخیره شد.",
        "Encryption was unavailable; the key was saved in QGIS settings.",
    ),
    "key.plain_notice": (
        "کلید بدون رمزنگاری در تنظیمات QGIS ذخیره شده است.",
        "The key is stored in QGIS settings without encryption.",
    ),
    "key.locked": (
        "کلید رمزنگاری شده، اما رمز اصلی QGIS تأیید نشد.",
        "The key is encrypted, but the QGIS master password was not confirmed.",
    ),
    "key.log_plain": (
        "کلید API بدون رمزنگاری در QgsSettings ذخیره شد.",
        "The API key was saved in QgsSettings without encryption.",
    ),
    "connection.saved": ("اتصال این تب ذخیره شد.", "This tab's connection was saved."),
    "connection.saved_next": (
        "اتصال این تب ذخیره شد. حالا درخواست بنویسید و تولید را بزنید.",
        "This tab's connection was saved. Write a request and press Generate.",
    ),
    "connection.tested_next": (
        "اتصال موفق بود. در صورت نیاز ذخیره کنید، بعد درخواست بنویسید و تولید را بزنید.",
        "Connection OK. Save if needed, then write a request and press Generate.",
    ),
    "connection.applied_all": (
        "همین اتصال روی هر سه تب ذخیره شد. حالا درخواست بنویسید و تولید را بزنید.",
        "This connection was saved on all three tabs. Write a request and press Generate.",
    ),
    "connection.need_all": (
        "نشانی پایه، کلید API و نام مدل را وارد کنید، بعد ذخیره را بزنید.",
        "Enter the base URL, API key, and model name, then press Save.",
    ),
    "connection.need_all_apply": (
        "برای اعمال روی همهٔ تب‌ها، نشانی پایه، کلید API و نام مدل را وارد کنید.",
        "To apply to all tabs, enter the base URL, API key, and model name.",
    ),
    "connection.need_url_model": (
        "نشانی پایه و نام مدل را وارد کنید.",
        "Enter the base URL and model name.",
    ),
    "connection.need_url_key": (
        "نشانی پایه و کلید API را وارد کنید.",
        "Enter the base URL and API key.",
    ),
    "connection.need_model_key": (
        "نام مدل و کلید API را وارد کنید.",
        "Enter the model name and API key.",
    ),
    "connection.need_key": (
        "کلید API را وارد کنید. برای localhost می‌تواند خالی بماند.",
        "Enter the API key. On localhost it may stay empty.",
    ),
    "connection.canceled": ("آزمایش اتصال لغو شد.", "Connection test canceled."),
    "connection.preset": (
        "نشانی محلی در فرم گذاشته شد. کلید ذخیره‌شده تا دکمهٔ ذخیره عوض نمی‌شود.",
        "The local URL is in the form. The stored key stays until you click Save.",
    ),
    "connection.summary": ("{model} روی {host}", "{model} on {host}"),
    "connection.no_host": ("بدون میزبان", "no host"),
    "connection.no_model": ("بدون مدل", "no model"),
    "connection.test_hint": (
        "برای آزمایش، تست اتصال را بزنید.",
        "Click Test connection to check it.",
    ),
    "connection.trimmed": (
        "{message} {count} مدل اول در فهرست گذاشته شد.",
        "{message} The first {count} models were added to the list.",
    ),
    "url.empty": ("نشانی پایه را وارد کنید.", "Enter a base URL."),
    "url.scheme": (
        "نشانی باید با http:// یا https:// شروع شود.",
        "The URL must start with http:// or https://.",
    ),
    "url.secret": (
        "کلید را داخل نشانی ننویسید؛ آن را فقط در فیلد کلید وارد کنید.",
        "Do not put the key in the URL. Enter it only in the key field.",
    ),
    "url.host": ("نام میزبان در نشانی پیدا نشد.", "The URL has no host name."),
    "url.https": (
        "برای سرورهای غیر از localhost فقط https مجاز است.",
        "Only https is allowed for servers other than localhost.",
    ),
    "scan.syntax": (
        "خطای نحوی در خط {line}. کد را اصلاح کنید و دوباره اجرا کنید.",
        "Syntax error on line {line}. Fix the code and run it again.",
    ),
    "scan.system": (
        "در کد، فرمان سیستم دیده می‌شود. افزونه جلوی آن را نمی‌گیرد.",
        "The code may call a system command. The plugin will not block it.",
    ),
    "scan.file": (
        "در کد، حذف فایل یا پوشه دیده می‌شود.",
        "The code may delete a file or folder.",
    ),
    "scan.dynamic": (
        "در کد، eval یا exec یا import پویا دیده می‌شود.",
        "The code uses eval, exec, or a dynamic import.",
    ),
    "scan.layer": (
        "در کد، دادهٔ لایه ممکن است عوض یا حذف شود. روی کپی داده امن‌تر است.",
        "The code may change or delete layer data. A copy of the data is safer.",
    ),
    "scan.write": (
        "در کد، نوشتن در فایل دیده می‌شود.",
        "The code may write to a file.",
    ),
    "scan.network": (
        "در کد، دسترسی شبکه دیده می‌شود.",
        "The code may use the network.",
    ),
    "http.canceled": ("آزمایش اتصال لغو شد.", "Connection test canceled."),
    "http.auth": (
        "دسترسی رد شد. کلید API را بررسی کنید. برای سرور محلی کلید می‌تواند خالی باشد.",
        "Access was denied. Check the API key. A local server may use an empty key.",
    ),
    "http.not_found": (
        "مسیر models پیدا نشد. نشانی پایه را معمولاً تا /v1 وارد کنید.",
        "The models path was not found. The base URL usually ends at /v1.",
    ),
    "http.rate": (
        "تعداد درخواست زیاد بود. کمی بعد دوباره تست کنید.",
        "Too many requests. Try the test again shortly.",
    ),
    "http.server": (
        "سرور خطا داد (کد {status}). کمی بعد دوباره تست کنید.",
        "The server returned an error (code {status}). Try the test again shortly.",
    ),
    "http.rejected": (
        "سرور درخواست را رد کرد (کد {status}).{extra}",
        "The server rejected the request (code {status}).{extra}",
    ),
    "http.html": (
        "پاسخ، فهرست مدل نبود. نشانی پایه را تا /v1 بررسی کنید.",
        "The reply was not a model list. Check that the base URL ends at /v1.",
    ),
    "http.empty": (
        "اتصال برقرار شد، اما پاسخ خالی بود. نام مدل را خودتان بنویسید.",
        "Connected, but the reply was empty. Type the model name yourself.",
    ),
    "http.json": (
        "سرور پاسخ JSON معتبر نداد. نشانی پایه را بررسی کنید.",
        "The server did not return valid JSON. Check the base URL.",
    ),
    "http.connected": (
        "اتصال برقرار شد. {count} مدل دریافت شد.",
        "Connected. {count} models were received.",
    ),
    "http.no_list": (
        "اتصال برقرار شد، اما فهرستی از مدل‌ها در پاسخ نبود. نام مدل را خودتان بنویسید.",
        "Connected, but the reply had no model list. Type the model name yourself.",
    ),
    "http.refused": (
        "سرور اتصال را نپذیرفت. سرویس را روشن کنید و نشانی را بررسی کنید.",
        "The server refused the connection. Start the service and check the URL.",
    ),
    "http.dns": (
        "میزبان پیدا نشد. نشانی پایه را بررسی کنید.",
        "The host was not found. Check the base URL.",
    ),
    "http.ssl": (
        "گواهی SSL تأیید نشد. بررسی گواهی در QGIS خاموش نمی‌شود.",
        "The SSL certificate was not accepted. QGIS certificate checks stay on.",
    ),
    "http.redirect": (
        "تغییر مسیر نشانی نامعتبر بود. نشانی پایه را بررسی کنید.",
        "The redirect was not valid. Check the base URL.",
    ),
    "http.proxy": (
        "اتصال از طریق پروکسی QGIS برقرار نشد. تنظیم پروکسی را بررسی کنید.",
        "The connection through the QGIS proxy failed. Check the proxy settings.",
    ),
    "http.server_short": (
        "سرور خطا داد. کمی بعد دوباره تست کنید.",
        "The server returned an error. Try the test again shortly.",
    ),
    "http.generic": (
        "اتصال برقرار نشد. نشانی، پروکسی QGIS و روشن بودن سرور را بررسی کنید.",
        "Could not connect. Check the URL, the QGIS proxy, and that the server is running.",
    ),
    "http.none": (
        "پاسخی از سرور نرسید. نشانی و اتصال شبکه را بررسی کنید.",
        "No reply arrived. Check the URL and the network connection.",
    ),
    "chat.canceled": ("درخواست لغو شد.", "The request was canceled."),
    "chat.auth": (
        "دسترسی رد شد. کلید API همین تب را بررسی کنید.",
        "Access was denied. Check this tab's API key.",
    ),
    "chat.not_found": (
        "مسیر گفتگو پیدا نشد. نشانی پایه را معمولاً تا /v1 وارد کنید.",
        "The chat path was not found. The base URL usually ends at /v1.",
    ),
    "chat.rate": (
        "تعداد درخواست زیاد بود. کمی بعد دوباره تولید کنید.",
        "Too many requests. Generate again shortly.",
    ),
    "chat.server": (
        "سرور خطا داد (کد {status}). کمی بعد دوباره تولید کنید.",
        "The server returned an error (code {status}). Generate again shortly.",
    ),
    "chat.rejected": (
        "سرور درخواست را رد کرد (کد {status}).{extra}",
        "The server rejected the request (code {status}).{extra}",
    ),
    "chat.empty": (
        "سرور متنی برنگرداند. نام مدل و نشانی را بررسی کنید.",
        "The server returned no text. Check the model name and the URL.",
    ),
    "chat.ok": ("پاسخ دریافت شد.", "Reply received."),
    "chat.refused": (
        "سرور اتصال را نپذیرفت. سرویس و نشانی را بررسی کنید.",
        "The server refused the connection. Check the service and the URL.",
    ),
    "chat.proxy": (
        "اتصال از طریق پروکسی QGIS برقرار نشد.",
        "The connection through the QGIS proxy failed.",
    ),
    "chat.generic": (
        "درخواست به مدل انجام نشد. نشانی، مدل و کلید را بررسی کنید.",
        "The model request failed. Check the URL, model, and key.",
    ),
    "chat.no_model": ("نام مدل این تب را وارد کنید.", "Enter this tab's model name."),
    "chat.no_prompt": ("متن درخواست را بنویسید.", "Write a request first."),
    "chat.no_network": (
        "دسترسی شبکه‌ی QGIS در دسترس نیست.",
        "The QGIS network is not available.",
    ),
    "timeout.connection": (
        "زمان اتصال تمام شد ({seconds} ثانیه پاسخی نرسید). اگر این سرویس داخلی بدون VPN باز می‌شود، QGIS را از VPN خارج کنید. اگر فقط از پشت VPN به آن می‌رسید، VPN را روشن نگه دارید و نشانی را بررسی کنید.",
        "The connection timed out (no reply in {seconds} seconds). If this internal service opens without a VPN, disconnect QGIS from the VPN. If the VPN is the only route, keep it on and check the URL.",
    ),
    "timeout.generation": (
        "زمان پاسخ مدل تمام شد ({seconds} ثانیه پاسخ کامل نرسید). مدل داخلی گاهی کند است. اگر سرویس داخل شبکهٔ خودتان است و بدون VPN باز می‌شود، QGIS را از VPN خارج کنید و دوباره تلاش کنید. اگر دسترسی فقط با VPN ممکن است، VPN باید روشن بماند.",
        "The model timed out (no complete reply in {seconds} seconds). A local model can be slow. If the service is on your own network and opens without a VPN, disconnect QGIS from the VPN and try again. If the VPN is the only route, keep it on.",
    ),
    "progress.connect": ("در حال اتصال…", "Connecting…"),
    "progress.generate": ("در حال تولید…", "Generating…"),
    "progress.fix": ("در حال اصلاح با خطای قبلی…", "Revising the previous error…"),
    "progress.refine": ("در حال اصلاح خروجی…", "Refining the output…"),
    "progress.send": ("در حال فرستادن درخواست…", "Sending the request…"),
    "progress.wait": ("منتظر پاسخ مدل…", "Waiting for the model…"),
    "progress.receive": ("در حال دریافت پاسخ…", "Receiving the reply…"),
    "progress.models": ("در حال دریافت فهرست مدل‌ها…", "Receiving the model list…"),
    "progress.run": (
        "در حال اجرای کد… QGIS ممکن است مکث کند. لغو وسط اجرا ممکن نیست.",
        "Running the code… QGIS may pause. Cancel cannot stop a run in progress.",
    ),
    "status.run_no_cancel": (
        "اجرا در جریان است؛ لغو وسط اجرا ممکن نیست تا کار تمام شود.",
        "A run is in progress; Cancel cannot stop it until it finishes.",
    ),
    "progress.elapsed": ("{label} ({seconds} ثانیه)", "{label} ({seconds} s)"),
    "log.generate": ("درخواست مدل به {host}", "Model request to {host}"),
    "log.generate_result": (
        "نتیجهٔ درخواست مدل: وضعیت={status} انتقال={transport}",
        "Model request result: status={status} transport={transport}",
    ),
    "log.test": ("آزمایش اتصال به {host}", "Connection test to {host}"),
    "log.test_result": (
        "نتیجهٔ آزمایش اتصال: وضعیت={status} انتقال={transport}",
        "Connection test result: status={status} transport={transport}",
    ),
    "log.run_failed": (
        "اجرای کد ناموفق بود: {name}",
        "Code execution failed: {name}",
    ),
    "log.tool_failed": (
        "باز کردن ابزار ناموفق بود: {name}",
        "Opening the tool failed: {name}",
    ),
    "system.code": (
        "You write PyQGIS for the QGIS Python console. The code may use iface and qgis.core. Use iface.activeLayer() for the current vector layer. Do not call mapLayersByName with a guessed, short, or partial name. If you must look up a layer, use the exact Layer name from the message context and stop with a clear message when the list is empty. Never index [0] on a possibly empty list. Return exactly one python fenced block, then a short explanation in Persian. Do not suggest deleting files.",
        "You write PyQGIS for the QGIS Python console. The code may use iface and qgis.core. Use iface.activeLayer() for the current vector layer. Do not call mapLayersByName with a guessed, short, or partial name. If you must look up a layer, use the exact Layer name from the message context and stop with a clear message when the list is empty. Never index [0] on a possibly empty list. Return exactly one python fenced block, then a short explanation in English. Do not suggest deleting files.",
    ),
    "system.expression": (
        "You write one provider-compatible layer filter (subset string), usually simple field comparisons such as \"pop\" > 1000. Do not use Field Calculator geometry helpers: no $geometry, $area, area(), length(), transform(), layer_property, or @layer. Return the filter in one text fenced block, then a short explanation in Persian. Do not return Python.",
        "You write one provider-compatible layer filter (subset string), usually simple field comparisons such as \"pop\" > 1000. Do not use Field Calculator geometry helpers: no $geometry, $area, area(), length(), transform(), layer_property, or @layer. Return the filter in one text fenced block, then a short explanation in English. Do not return Python.",
    ),
    "system.processing": (
        "You suggest installed QGIS Processing algorithms and the order of analysis steps. Use only algorithm ids that appear in the catalog inside the user message. Return one text fenced block. Each line is: algorithm_id — short Persian reason. Put a short Persian overview before the fence. Do not invent ids, do not return Python, and do not say the tools were executed.",
        "You suggest installed QGIS Processing algorithms and the order of analysis steps. Use only algorithm ids that appear in the catalog inside the user message. Return one text fenced block. Each line is: algorithm_id — short English reason. Put a short English overview before the fence. Do not invent ids, do not return Python, and do not say the tools were executed.",
    ),
}


def get_language() -> str:
    """Return ``fa`` or ``en``."""
    return _LANGUAGE


def is_rtl() -> bool:
    """Return True when the interface is Persian."""
    return _LANGUAGE == "fa"


def set_language(code: str) -> str:
    """Apply ``fa`` or ``en``. Any other value leaves the current language."""
    global _LANGUAGE
    if code in {"fa", "en"}:
        _LANGUAGE = code
    return _LANGUAGE


def load_language() -> str:
    """Read the saved language. The default is Persian."""
    settings = _settings()
    if settings is None:
        return set_language("fa")
    stored = settings.value(_SETTINGS_KEY, "fa")
    return set_language(stored if isinstance(stored, str) else "fa")


def remember_language(code: str) -> str:
    """Apply a language and store it. The value is not a secret."""
    chosen = set_language(code)
    settings = _settings()
    if settings is not None:
        settings.setValue(_SETTINGS_KEY, chosen)
    return chosen


def text(key: str, language: str | None = None, **values: object) -> str:
    """Return one message. Unknown keys return the key itself."""
    pair = _TEXT.get(key)
    if pair is None:
        return key
    language = language if language in {"fa", "en"} else _LANGUAGE
    template = pair[0] if language == "fa" else pair[1]
    if not values:
        return template
    try:
        return template.format(**values)
    except (IndexError, KeyError, ValueError):
        return template


def digits(value: int) -> str:
    """Persian digits while the interface is Persian, otherwise ASCII."""
    raw = str(value)
    if _LANGUAGE != "fa":
        return raw
    return "".join("۰۱۲۳۴۵۶۷۸۹"[int(digit)] for digit in raw)


def key_for(message: str) -> str:
    """Return the catalog key whose plain wording equals ``message``."""
    for key, pair in _TEXT.items():
        if "{" in pair[0] or "{" in pair[1]:
            continue
        if message in pair:
            return key
    return ""


def catalog_pairs() -> dict[str, tuple[str, str]]:
    """Return a copy of the catalogs for tests."""
    return dict(_TEXT)


def _settings():
    try:
        from qgis.core import QgsApplication, QgsSettings
    except ImportError:
        return None
    if QgsApplication.instance() is None:
        return None
    return QgsSettings()
