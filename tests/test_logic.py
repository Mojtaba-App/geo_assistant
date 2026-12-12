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
    text = (_ROOT / "metadata.txt").read_text(encoding="utf-8")
    fields = dict(re.findall(r"(?m)^([A-Za-z0-9_]+)=(.+)$", text))
    assert fields["qgisMinimumVersion"] == "3.40"
    assert fields["qgisMaximumVersion"] == "4.99"
    assert fields["version"] == "0.10.4"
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
        "tip.apply_all",
        "status.first_run",
        "status.sample_applied",
        "status.need_output",
        "connection.saved_next",
        "connection.tested_next",
        "connection.applied_all",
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
    assert "لایهٔ برداری" in html_fa
    assert "Field Calculator" in html_fa
    assert "PDF" in html_fa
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
    assert "monospace_font" not in run_dialogs
    from geo_assistant.core.export_output import html_document

    page = html_document("نام\tمقدار\nآزمایش\t1")
    assert "Vazirmatn" in page
    assert "Consolas" not in page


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


def test_followup_attaches_only_the_same_failed_prompt() -> None:
    from geo_assistant.core.followup import followup_note

    note = followup_note("حریم", "حریم", "AttributeError: missing")
    assert "AttributeError" in note
    assert followup_note("فاصله", "حریم", "AttributeError: missing") == ""
    assert followup_note("حریم", "حریم", "   ") == ""
    clipped = followup_note("حریم", "حریم", "x" * 2000)
    assert clipped.endswith("…")
    assert "x" * 1500 not in clipped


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
