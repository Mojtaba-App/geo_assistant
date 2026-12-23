"""Pure tests for parsing, scanning, URLs, and text direction."""

import json
import re
from pathlib import Path

from geo_assistant.core.code_scan import scan_code
from geo_assistant.core.http_interpret import interpret_models_http
from geo_assistant.core.packaging import release_problems
from geo_assistant.core.processing_plan import processing_steps, render_plan
from geo_assistant.core.reply_text import (
    expression_from_reply,
    interpret_chat_http,
    split_fenced,
)
from geo_assistant.core.urls import is_loopback, models_endpoint, validate_base_url
from geo_assistant.utils.text import (
    contains_rtl_letter,
    first_strong_direction,
    isolate_ltr_runs,
    iter_bidi_chunks,
    message_base_direction,
)

_ROOT = Path(__file__).resolve().parents[1]


def test_metadata_supports_qgis3_and_qgis4() -> None:
    from geo_assistant.core.packaging import plugin_version

    text = (_ROOT / "metadata.txt").read_text(encoding="utf-8")
    fields = dict(re.findall(r"(?m)^([A-Za-z0-9_]+)=(.+)$", text))
    assert fields["qgisMinimumVersion"] == "3.40"
    assert fields["qgisMaximumVersion"] == "4.99"
    assert fields["version"] == "0.10.5"
    assert plugin_version(_ROOT) == fields["version"]
    assert plugin_version() == fields["version"]
    assert fields["experimental"] == "False"
    assert fields["author"] == "program4dev"
    assert release_problems(_ROOT) == []
    assert not (_ROOT / "resources.py").exists()


def test_release_zip_excludes_dev_trees() -> None:
    from geo_assistant.core.packaging import iter_plugin_files, zip_member_name

    members = {zip_member_name(path.relative_to(_ROOT)) for path in iter_plugin_files(_ROOT)}
    assert "geo_assistant/.bandit" in members
    assert "geo_assistant/.secrets.baseline" in members
    assert not any("/tests/" in name for name in members)
    assert not any("/scripts/" in name for name in members)
    assert not any(name.endswith(".db") for name in members)


def test_new_ux_catalog_keys_exist() -> None:
    from geo_assistant.core.i18n import catalog_pairs

    pairs = catalog_pairs()
    for key in (
        "button.apply_all",
        "button.history",
        "button.refine",
        "tip.refine",
        "dialog.refine.title",
        "dialog.refine.body",
        "dialog.refine.hint",
        "dialog.refine.need_text",
        "status.need_refine",
        "status.need_refine_prompt",
        "status.refine_canceled",
        "progress.refine",
        "step.tip",
        "tip.history",
        "history.empty",
        "history.restored",
        "tip.apply_all",
        "status.first_run",
        "status.sample_applied",
        "status.need_output",
        "connection.saved_next",
        "connection.tested_next",
        "connection.applied_all",
        "connection.need_all",
        "connection.need_all_apply",
        "connection.need_key",
        "sample.fields",
        "sample.selected",
        "sample.clip",
        "filter.not_subset",
        "status.need_layer",
        "status.need_active_layer",
        "status.busy_locked",
        "export.copy",
        "export.txt",
        "export.html",
        "export.csv",
        "export.xlsx",
        "export.pdf",
        "export.saved",
    ):

        assert key in pairs
        assert pairs[key][0].strip()
        assert pairs[key][1].strip()


def test_chart_series_from_tabular_output() -> None:
    from geo_assistant.core.chart_series import (
        MAX_POINTS,
        infer_unit_code,
        parse_number,
        parse_number_with_unit,
        pie_slices,
        series_from_text,
    )
    from geo_assistant.core.i18n import catalog_pairs, set_language, text

    assert parse_number("۱۲٫۵") == 12.5
    assert parse_number("1,250") == 1250.0
    assert parse_number("50%") == 50.0
    assert parse_number_with_unit("12.5 ha") == (12.5, "ha")
    assert parse_number_with_unit("3 m²")[1] == "m2"
    assert parse_number("=1+2") is None
    assert parse_number("@ref") is None
    assert parse_number("<5") is None
    assert infer_unit_code("مساحت (هکتار)") == "ha"
    assert infer_unit_code("Area m2") == "m2"
    assert infer_unit_code("تعداد عوارض") == "count"
    assert infer_unit_code("share %") == "pct"

    series = series_from_text("نام\tمقدار\nرودخانه\t12.5\nجاده\t3\nپل\t4.5")
    assert series is not None
    assert series.supports_bar()
    assert series.supports_pie()
    assert [p.label for p in series.points] == ["رودخانه", "جاده", "پل"]
    assert [p.value for p in series.points] == [12.5, 3.0, 4.5]
    slices = pie_slices([p.value for p in series.points])
    assert len(slices) == 3
    assert abs(sum(span for _start, span in slices) - 360.0) < 1e-6

    long_name = "رودخانهٔ دائمی حوزهٔ آبریز کارون جنوبی"
    named = series_from_text(f"نام\tمقدار\n{long_name}\t12.5\nجاده\t3")
    assert named is not None
    assert named.points[0].label == long_name
    assert "…" not in named.points[0].label

    ha = series_from_text("کلاس\tمساحت (ha)\nA\t12.5\nB\t3")
    assert ha is not None
    assert ha.unit_code == "ha"
    from_cells = series_from_text("name\tvalue\nriver\t10 ha\nroad\t2 ha")
    assert from_cells is not None
    assert from_cells.unit_code == "ha"
    assert [p.value for p in from_cells.points] == [10.0, 2.0]

    negative = series_from_text("item\tvalue\na\t10\nb\t-2")
    assert negative is not None
    assert negative.supports_bar()
    assert not negative.supports_pie()
    assert series_from_text("hello world\nno table here") is None
    assert series_from_text("") is None

    lines = ["name\tvalue"] + [f"r{i}\t{i + 1}" for i in range(MAX_POINTS + 5)]
    big = series_from_text("\n".join(lines))
    assert big is not None
    assert big.truncated
    assert len(big.points) == MAX_POINTS

    pairs = catalog_pairs()
    assert pairs["chart.bar"][0]
    assert pairs["chart.pie"][1] == "Pie chart"
    assert pairs["chart.unit.ha"] == ("ha", "ha")
    assert pairs["chart.unit.m2"] == ("m²", "m²")
    assert pairs["chart.unit.count"] == ("n", "n")
    assert "ha = هکتار" in pairs["chart.unit.legend"][0]
    assert "n = تعداد" in pairs["chart.unit.legend"][0]
    assert "ha = hectare" in pairs["chart.unit.legend"][1]
    assert "n = count" in pairs["chart.unit.legend"][1]
    set_language("fa")
    assert "میله" in text("chart.bar")
    assert text("chart.unit.ha") == "ha"
    assert "هکتار" in text("chart.unit.legend")
    set_language("en")
    assert text("chart.pie") == "Pie chart"
    assert text("chart.unit.pct") == "%"
    assert "hectare" in text("chart.unit.legend")
    set_language("fa")


def test_table_parse_and_export_roundtrip(tmp_path) -> None:
    from geo_assistant.core.export_output import export_output, html_document, rich_body_html
    from geo_assistant.core.table_parse import parse_table

    tabular = "نام\tمقدار\nرودخانه\t12.5\nجاده\t3"
    rows = parse_table(tabular)
    assert rows == [["نام", "مقدار"], ["رودخانه", "12.5"], ["جاده", "3"]]
    body = rich_body_html(tabular)
    assert "<table" in body
    assert "dir=\"ltr\"" in body
    assert "رودخانه" in body
    html = html_document(tabular)
    assert "charset" in html.lower()
    txt = tmp_path / "out.txt"
    assert export_output(txt, "hello", "txt") == ""
    assert txt.read_text(encoding="utf-8") == "hello"
    csv_path = tmp_path / "out.csv"
    assert export_output(csv_path, tabular, "csv") == ""
    assert "رودخانه" in csv_path.read_text(encoding="utf-8-sig")
    xlsx = tmp_path / "out.xlsx"
    assert export_output(xlsx, tabular, "xlsx") == ""
    assert xlsx.stat().st_size > 40
    assert export_output(tmp_path / "out.bin", "x", "bin") == "export.unsupported"


def test_filter_expr_detects_calculator_not_subset_sql() -> None:
    from geo_assistant.core.filter_expr import looks_like_field_calculator

    assert looks_like_field_calculator(
        "round(area(transform($geometry, layer_property(@layer, 'crs'), "
        "'EPSG:32639')) / 10000, 2)"
    )
    assert looks_like_field_calculator("$geometry")
    assert looks_like_field_calculator("area($geometry)")
    assert not looks_like_field_calculator('"pop" > 1000')
    assert not looks_like_field_calculator('"area" > 1000')
    assert not looks_like_field_calculator("")


def test_status_auto_clear_rules() -> None:
    from geo_assistant.core.status_clear import STATUS_CLEAR_MS, should_auto_clear

    assert STATUS_CLEAR_MS == 4000
    assert should_auto_clear("ok")
    assert should_auto_clear("ok", "connection.saved")
    assert should_auto_clear("plain", "status.copied")
    assert should_auto_clear("plain", "status.sample_applied")
    assert should_auto_clear("plain", "connection.canceled")
    assert should_auto_clear("plain", "connection.saved_next")
    assert not should_auto_clear("alert")
    assert not should_auto_clear("guide")
    assert not should_auto_clear("plain", "status.ready")
    assert not should_auto_clear("plain", "status.first_run")
    assert not should_auto_clear("plain")


def test_help_guide_covers_workflow_steps() -> None:
    from geo_assistant.core.help_guide import SECTIONS, body_html, help_html
    from geo_assistant.core.i18n import catalog_pairs, set_language, text

    pairs = catalog_pairs()
    assert pairs["tab.help"][0] == "راهنما"
    assert "Help" in pairs["tab.help"][1]
    assert pairs["version.label"] == ("نسخه {version}", "Version {version}")
    assert "{version}" not in text("version.label", version="0.10.4")
    assert "0.10.4" in text("version.label", language="en", version="0.10.4")
    for title_key, body_key in SECTIONS:
        assert title_key in pairs
        assert body_key in pairs
        assert "sk-" not in pairs[body_key][0].lower()
        assert "sk-" not in pairs[body_key][1].lower()
    set_language("fa")
    html_fa = help_html()
    assert "پیکربندی اتصال" in html_fa
    assert "تست اتصال" in html_fa
    assert "تولید" in html_fa
    assert "لایهٔ برداری" in html_fa or "فهرست همان تب" in html_fa
    assert "تاریخچه" in html_fa
    assert "۱۲" in html_fa
    assert "خودکار" in html_fa
    assert "نوار بالا" in html_fa
    assert "اعمال روی همهٔ تب‌ها" in html_fa
    assert "کلید لازم" in html_fa
    assert "Field Calculator" in html_fa
    assert "PDF" in html_fa
    assert "نمودار" in html_fa
    assert "آیکون" in html_fa
    assert "اصلاح" in html_fa
    assert "اگر باید عوض شود" in html_fa
    assert "کادر اصلاح خالی" in html_fa
    assert "ha" in html_fa
    assert "<script" not in html_fa.lower()
    assert body_html("خط\n• مورد یک\n• مورد دو").count("<li>") == 2
    set_language("en")
    html_en = help_html()
    assert "Configure the connection" in html_en
    assert "Test the connection" in html_en
    assert "Generate" in html_en
    assert "vector layer" in html_en
    assert "Field Calculator" in html_en
    assert "PDF" in html_en
    assert "bar-chart" in html_en
    assert "Refine" in html_en
    assert "press Refine" in html_en
    assert "Refine box is empty" in html_en
    assert "ha" in html_en
    assert "Apply to all tabs" in html_en
    assert "need a key" in html_en
    assert "History" in html_en
    assert "12" in html_en
    assert "does not generate" in html_en
    assert text("help.safety.title").startswith("10")
    set_language("fa")


def test_vazirmatn_fonts_are_local_and_licensed() -> None:
    font_dir = _ROOT / "fonts" / "vazirmatn"
    ofl = (font_dir / "OFL.txt").read_text(encoding="utf-8")
    notice = (font_dir / "NOTICE.txt").read_text(encoding="utf-8")
    assert "SIL OPEN FONT LICENSE" in ofl
    assert "v33.003" in notice
    assert "rastikerdar/vazirmatn" in notice
    faces = (
        "Vazirmatn-Regular.ttf",
        "Vazirmatn-Medium.ttf",
        "Vazirmatn-SemiBold.ttf",
        "Vazirmatn-Bold.ttf",
    )
    for name in faces:
        assert (font_dir / name).is_file(), name
    source = (_ROOT / "ui" / "typeface.py").read_text(encoding="utf-8")
    assert "FAMILY = \"Vazirmatn\"" in source
    assert "addApplicationFont" in source
    assert "font_css" in source
    assert "report_font" in source
    assert "report_font_css" in source
    assert "http://" not in source and "https://" not in source
    buttons = (_ROOT / "ui" / "buttons.py").read_text(encoding="utf-8")
    assert "font_css()" in buttons
    run_dialogs = (_ROOT / "ui" / "run_dialogs.py").read_text(encoding="utf-8")
    assert "report_font" in run_dialogs
    assert "ChartBar" in run_dialogs
    assert "monospace_font" not in run_dialogs
    assert (_ROOT / "core" / "chart_series.py").is_file()
    assert (_ROOT / "ui" / "chart_bar.py").is_file()
    assert (_ROOT / "ui" / "chart_paint.py").is_file()
    assert (_ROOT / "ui" / "chart_dialog.py").is_file()
    assert (_ROOT / "ui" / "chart_icons.py").is_file()
    paint_src = (_ROOT / "ui" / "chart_paint.py").read_text(encoding="utf-8")
    assert "chart_size" in paint_src
    assert "TextWordWrap" in paint_src
    dialog_src = (_ROOT / "ui" / "chart_dialog.py").read_text(encoding="utf-8")
    assert "geoAssistantChartUnitLegend" not in dialog_src
    assert "chart_size" in dialog_src
    chart_bar_src = (_ROOT / "ui" / "chart_bar.py").read_text(encoding="utf-8")
    assert "chart_icon" in chart_bar_src
    assert "setAccessibleName" in chart_bar_src

    from geo_assistant.core.export_output import html_document

    page = html_document("نام\tمقدار\nآزمایش\t1")
    assert "Vazirmatn" in page
    assert "Consolas" not in page


def test_connection_setup_requires_url_model_and_key() -> None:
    from geo_assistant.core.connection_ready import connection_setup_error
    from geo_assistant.core.i18n import set_language, text

    assert connection_setup_error("", "", "") == "connection.need_all"
    assert connection_setup_error("", "gpt", "") == "connection.need_url_key"
    assert connection_setup_error("https://api.openai.com/v1", "", "sk") == "chat.no_model"
    assert (
        connection_setup_error("https://api.openai.com/v1", "gpt", "")
        == "connection.need_key"
    )
    assert connection_setup_error("https://api.openai.com/v1", "gpt", "sk") == ""
    assert connection_setup_error("http://127.0.0.1:11434/v1", "llama", "") == ""
    set_language("fa")
    assert "اعمال روی همهٔ تب‌ها" in text("connection.need_all_apply")
    set_language("en")
    assert "apply to all tabs" in text("connection.need_all_apply").lower()
    set_language("fa")


def test_code_system_requires_active_layer_lookup() -> None:
    from geo_assistant.core.i18n import set_language, text

    set_language("en")
    prompt = text("system.code")
    assert "iface.activeLayer()" in prompt
    assert "mapLayersByName" in prompt
    assert "[0]" in prompt
    set_language("fa")


def test_url_rules() -> None:
    assert validate_base_url("") == "نشانی پایه را وارد کنید."
    assert validate_base_url("http://10.0.0.5:1234/v1") is not None
    assert validate_base_url("http://127.0.0.1:11434/v1") is None
    assert validate_base_url("http://localhost:1234/v1") is None
    assert validate_base_url("https://api.openai.com/v1") is None
    assert (
        models_endpoint("https://api.openai.com/v1/")
        == "https://api.openai.com/v1/models"
    )
    assert is_loopback("127.5.0.1")
    assert not is_loopback("192.168.1.1")


def test_direction() -> None:
    assert first_strong_direction("مساحت") == "rtl"
    assert first_strong_direction("buffer the layer") == "ltr"
    assert first_strong_direction("123") == ""
    assert contains_rtl_letter("buffer لایه")
    assert not contains_rtl_letter("buffer")
    mixed = "تعداد عارضه: 170050 | مجموع مساحت: 149,877,187.63 m² (14,987.7188 ha)"
    assert message_base_direction(mixed) == "rtl"
    kinds = [kind for kind, _chunk in iter_bidi_chunks(mixed)]
    assert "rtl" in kinds
    assert "ltr" in kinds
    isolated = isolate_ltr_runs(mixed)
    assert "\u2066" in isolated
    assert "170050" in isolated
    assert "14,987.7188 ha" in isolated
    assert isolate_ltr_runs("print(1)") == "print(1)"


def test_chat_response_and_fence() -> None:
    body = '{"choices":[{"message":{"content":"```python\\nprint(1)\\n```\\nتوضیح"}}]}'
    ok, _message, content = interpret_chat_http(200, body, None, "")
    assert ok
    code, explanation = split_fenced(content)
    assert code == "print(1)"
    assert "توضیح" in explanation
    expression, note = expression_from_reply('جمعیت بیش از هزار\n"pop" > 1000')
    assert expression == '"pop" > 1000'
    assert "جمعیت" in note


def test_chat_redacts_key_and_rejects_html() -> None:
    secret = "test-redact-token-000"
    body = '{"error":{"message":"bad key test-redact-token-000"}}'
    ok, message, content = interpret_chat_http(400, body, None, secret)
    assert not ok
    assert content == ""
    assert secret not in message
    assert "••••" in message
    ok, message, content = interpret_chat_http(200, "<html>login</html>", None, "")
    assert not ok
    assert content == ""


def test_timeout_messages_name_the_limit_and_vpn() -> None:
    ok, message, models = interpret_models_http(None, "", "timeout", "")
    assert not ok
    assert models == []
    assert "۲۰" in message
    assert "VPN" in message
    ok, message, content = interpret_chat_http(None, "", "timeout", "")
    assert not ok
    assert content == ""
    assert "۹۰" in message
    assert "VPN" in message
    _ok, canceled, _models = interpret_models_http(None, "", "canceled", "")
    assert "لغو" in canceled
    assert "VPN" not in canceled


def test_processing_plan_keeps_order_and_ignores_prose() -> None:
    text = (
        "اول محدوده را آماده کنید.\n"
        "```text\n"
        "1. native:buffer — حریم بساز\n"
        "native:clip — برش بزن\n"
        "not an id\n"
        "native:buffer — تکرار\n"
        "```"
    )
    steps, overview = processing_steps(text)
    assert steps == [("native:buffer", "حریم بساز"), ("native:clip", "برش بزن")]
    assert "محدوده" in overview
    assert render_plan(steps).splitlines()[0].startswith("1. native:buffer")


def test_code_scan_flags_risk_and_accepts_plain_pyqgis() -> None:
    risky = scan_code("import os\nos.remove('a')\neval('1')\nimport subprocess\n")
    assert any("حذف فایل" in item for item in risky)
    assert any("eval" in item for item in risky)
    assert any("فرمان سیستم" in item for item in risky)
    assert any("افزونه جلوی آن را نمی‌گیرد" in item for item in risky)
    assert scan_code("layer = iface.activeLayer()\nprint(layer.name())\n") == []
    assert scan_code("def broken(:\n")[0].startswith("خطای نحوی")


def test_local_presets_stay_on_loopback() -> None:
    from geo_assistant.core.presets import LOCAL_PRESETS

    assert [name for name, _url in LOCAL_PRESETS] == ["Ollama", "LM Studio"]
    for _name, url in LOCAL_PRESETS:
        assert validate_base_url(url) is None


def test_refine_request_revises_output_without_running() -> None:
    from geo_assistant.core.i18n import set_language, text
    from geo_assistant.core.refine import (
        MAX_INSTRUCTION,
        MAX_OUTPUT,
        clip_text,
        original_request,
        refine_block_key,
        refine_user_text,
    )

    assert refine_block_key("مساحت", "", "کوتاه کن") == "status.need_output"
    assert refine_block_key("", "print(1)", "کوتاه کن") == "status.need_refine_prompt"
    assert refine_block_key("مساحت", "print(1)", "  ") == "status.need_refine"
    assert refine_block_key("مساحت", "print(1)", "کوتاه کن") == ""
    assert original_request("درخواست اصلی", "متن تازه") == "درخواست اصلی"
    assert original_request("", "متن کادر") == "متن کادر"
    payload = refine_user_text(
        original="مساحت را حساب کن",
        output="print(layer.area())",
        instruction="از لایهٔ فعال استفاده کن",
        failure="IndexError: list index out of range",
        context="Layer: Jamee — parcels",
        catalog="native:buffer | Buffer",
    )
    assert "Original request:" in payload
    assert "مساحت را حساب کن" in payload
    assert "Current result:" in payload
    assert "print(layer.area())" in payload
    assert "Revision request:" in payload
    assert "از لایهٔ فعال استفاده کن" in payload
    assert "IndexError" in payload
    assert "Layer: Jamee — parcels" in payload
    assert "native:buffer" in payload
    assert "Do not run code" in payload
    assert "sk-" not in payload.lower()
    long_out = "x" * (MAX_OUTPUT + 40)
    clipped = refine_user_text(
        original="a",
        output=long_out,
        instruction="b" * (MAX_INSTRUCTION + 20),
    )
    assert "x" * MAX_OUTPUT not in clipped
    assert clipped.count("…") >= 1
    assert clip_text("abcd", 3) == "ab…"
    set_language("fa")
    assert text("button.refine") == "اصلاح"
    assert "مثلاً" in text("dialog.refine.hint")
    set_language("en")
    assert text("button.refine") == "Refine"
    assert "For example" in text("dialog.refine.hint")
    assert "timed out" in text("timeout.generation", seconds="90").lower()
    assert "VPN" in text("timeout.generation", seconds="90")
    assert "Generate or Refine" in text("hint.cloud")
    set_language("fa")
    assert "تولید یا اصلاح" in text("hint.cloud")
    assert "دوباره تلاش کنید" in text("timeout.generation", seconds="۹۰")


def test_refine_dialog_copy_stays_bilingual() -> None:
    from geo_assistant.core.i18n import catalog_pairs, set_language, text
    from geo_assistant.utils.text import contains_rtl_letter

    pairs = catalog_pairs()
    keys = (
        "button.refine",
        "tip.refine",
        "dialog.refine.title",
        "dialog.refine.body",
        "dialog.refine.hint",
        "dialog.refine.need_text",
        "status.need_refine",
        "status.need_refine_prompt",
        "status.refine_canceled",
        "progress.refine",
        "chat.canceled",
        "chat.generic",
        "timeout.generation",
        "log.generate",
        "log.generate_result",
    )
    for key in keys:
        persian, english = pairs[key]
        assert contains_rtl_letter(persian), key
        assert not contains_rtl_letter(english), key
        assert persian != english, key
    set_language("fa")
    html_need = text("status.need_refine_prompt")
    assert "اصلاح" in html_need
    assert "تولید" not in html_need
    set_language("en")
    assert "Refine" in text("status.need_refine_prompt")
    assert "Generate" not in text("status.need_refine_prompt")
    source = (_ROOT / "ui" / "refine_dialog.py").read_text(encoding="utf-8")
    assert "PromptEdit" in source
    assert "setPlaceholderText" not in source
    assert "dialog.refine.need_text" in source
    assert "send.clicked.connect(dialog.accept)" not in source
    assert "send.clicked.connect(submit)" in source
    prompt_src = (_ROOT / "ui" / "prompt_edit.py").read_text(encoding="utf-8")
    assert "AlignRight" in prompt_src
    set_language("fa")


def test_followup_attaches_only_the_same_failed_prompt() -> None:
    from geo_assistant.core.followup import followup_note

    note = followup_note("حریم", "حریم", "AttributeError: missing")
    assert "AttributeError" in note
    assert followup_note("فاصله", "حریم", "AttributeError: missing") == ""
    assert followup_note("حریم", "حریم", "   ") == ""
    clipped = followup_note("حریم", "حریم", "x" * 2000)
    assert clipped.endswith("…")
    assert "x" * 1500 not in clipped


def test_step_tones_follow_generate_then_run() -> None:
    from geo_assistant.core.i18n import set_language, text
    from geo_assistant.core.step_state import step_tones

    assert step_tones(False, False) == ("current", "off")
    assert step_tones(True, False) == ("done", "off")
    assert step_tones(True, True) == ("done", "done")
    set_language("fa")
    assert text("button.generate") == "تولید"
    assert text("button.run") == "اجرا"
    assert "تولید" in text("step.tip", first="تولید", second="اجرا")
    set_language("en")
    assert text("button.generate") == "Generate"
    assert text("button.run") == "Run"
    assert "Generate" in text("step.tip", first="Generate", second="Run")
    set_language("fa")


def test_action_history_keeps_recent_unique_items() -> None:
    from geo_assistant.core.action_history import (
        dump_history,
        parse_history,
        preview_label,
        push_record,
    )

    records = []
    records = push_record(records, "مساحت را حساب کن", "print(1)", "generate")
    records = push_record(records, '"pop" > 10', '"pop" > 10', "filter")
    records = push_record(records, "مساحت را حساب کن", "print(1)", "run")
    assert len(records) == 2
    assert records[0].kind == "run"
    assert records[0].prompt == "مساحت را حساب کن"
    restored = parse_history(dump_history(records))
    assert [item.prompt for item in restored] == [
        "مساحت را حساب کن",
        '"pop" > 10',
    ]
    long_prompt = "کلمه " * 30
    assert preview_label(push_record([], long_prompt, "", "generate")[0]).endswith("…")
    assert parse_history("not-json") == []
    for index in range(15):
        records = push_record(records, f"p{index}", f"o{index}", "generate")
    assert len(records) == 12
    assert records[0].prompt == "p14"


def test_filter_history_undoes_one_level() -> None:
    from geo_assistant.core.filter_history import FilterHistory

    history = FilterHistory()
    history.remember("roads", "old")
    history.remember("roads", "newer")
    assert history.undo("roads") == "newer"
    assert history.undo("roads") is None
    history.remember("", "ignored")
    assert history.undo("") is None


def test_rank_catalog_uses_the_prompt_and_does_not_invent_ids() -> None:
    from geo_assistant.core.catalog_rank import rank_catalog

    lines = [
        "native:clip | Clip",
        "native:buffer | Buffer",
        "gdal:warpreproject | Warp",
    ]
    ranked = rank_catalog(lines, "یک حریم دور عارضه", limit=2)
    assert ranked[0] == "native:buffer | Buffer"
    assert all(line in lines for line in ranked)
    invented = rank_catalog(["native:clip | Clip"], "native:buffer حریم")
    assert invented == ["native:clip | Clip"]
    fallback = rank_catalog(lines, "موضوعی که واژه‌اش در فهرست نیست")
    assert fallback == ["native:clip | Clip", "native:buffer | Buffer"]
    many = [f"native:tool{index} | Tool {index}" for index in range(20)]
    assert len(rank_catalog(many, "موضوع ناشناس")) == 12


def test_render_plan_shows_the_toolbox_title() -> None:
    text = render_plan(
        [("native:buffer", "حریم بساز")],
        {"native:buffer": "Buffer"},
    )
    assert text.startswith("1. Buffer (native:buffer) — حریم بساز")


def test_floating_frame_stays_above_the_taskbar() -> None:
    from geo_assistant.core.frame_fit import fit_frame

    left, top, width, height = fit_frame(100, 700, 420, 500, 0, 0, 1280, 720)
    assert top + height <= 720
    assert height == 500
    assert left == 100
    left, top, width, height = fit_frame(20, 10, 400, 900, 0, 0, 1280, 720)
    assert height == 720
    assert top == 0
    assert width == 400


def test_limits_clip_and_chat_payload_sets_max_tokens() -> None:
    from geo_assistant.core.limits import (
        MAX_COMPLETION_TOKENS,
        MAX_RESPONSE_CHARS,
        chat_payload,
        clip_assistant_text,
    )

    short, cut = clip_assistant_text("ok")
    assert short == "ok" and not cut
    long_text = "x" * (MAX_RESPONSE_CHARS + 25)
    clipped, cut = clip_assistant_text(long_text)
    assert cut and len(clipped) == MAX_RESPONSE_CHARS
    payload = chat_payload("m", "sys", "user")
    assert payload["max_tokens"] == MAX_COMPLETION_TOKENS
    assert payload["model"] == "m"


def test_truncated_reply_is_flagged() -> None:
    from geo_assistant.core.limits import MAX_RESPONSE_CHARS
    from geo_assistant.core.reply_text import interpret_chat_http

    huge = "a" * (MAX_RESPONSE_CHARS + 10)
    body = json.dumps({"choices": [{"message": {"content": huge}}]})
    ok, message, content = interpret_chat_http(200, body, None, "")
    assert ok
    assert "کوتاه" in message
    assert len(content) == MAX_RESPONSE_CHARS


def test_packaging_release_checks_and_skips_caches() -> None:
    from pathlib import Path

    from geo_assistant.core.packaging import (
        PLUGIN_FOLDER_NAME,
        iter_plugin_files,
        release_problems,
        zip_member_name,
    )

    root = Path(__file__).resolve().parents[1]
    assert release_problems(root) == []
    files = iter_plugin_files(root)
    relatives = [path.relative_to(root).as_posix() for path in files]
    assert "LICENSE" in relatives
    assert "metadata.txt" in relatives
    assert all("__pycache__" not in item for item in relatives)
    assert all(not item.startswith(".git/") for item in relatives)
    assert all("/dist/" not in f"/{item}" for item in relatives)
    assert all("/qgis-upload/" not in f"/{item}" for item in relatives)
    assert zip_member_name(Path("LICENSE")).startswith(PLUGIN_FOLDER_NAME + "/")


def test_run_risk_strings_mention_copy_and_no_cancel() -> None:
    from geo_assistant.core.i18n import text

    assert "کپی" in text("dialog.run.risk_copy")
    assert "لغو" in text("dialog.run.risk_cancel")
    assert "لغو" in text("progress.run")


def test_language_catalog_is_complete_and_english_stays_latin() -> None:
    import string

    from geo_assistant.core.i18n import catalog_pairs, digits, set_language, text
    from geo_assistant.utils.text import contains_rtl_letter

    pairs = catalog_pairs()
    assert "button.generate" in pairs
    assert "system.code" in pairs
    for key, (persian, english) in pairs.items():
        assert persian and english, key
        assert not contains_rtl_letter(english), key
        persian_fields = {
            name for _, name, _, _ in string.Formatter().parse(persian) if name
        }
        english_fields = {
            name for _, name, _, _ in string.Formatter().parse(english) if name
        }
        assert persian_fields == english_fields, key
    assert set_language("de") == "fa"
    assert set_language("en") == "en"
    assert validate_base_url("") == "Enter a base URL."
    assert digits(20) == "20"
    assert "20" in text("timeout.connection", seconds=digits(20))
    assert "VPN" in text("timeout.generation", seconds=digits(90))
    assert not contains_rtl_letter(text("scan.file"))
    assert "Persian" not in text("system.code")
    assert "English" in text("system.code")
    set_language("fa")
    assert text("system.code").find("Persian") >= 0
    assert digits(90) == "۹۰"
