"""Pure tests for parsing, scanning, URLs, and text direction."""

from geo_assistant.core.code_scan import scan_code
from geo_assistant.core.http_interpret import interpret_models_http
from geo_assistant.core.processing_plan import processing_steps, render_plan
from geo_assistant.core.reply_text import (
    expression_from_reply,
    interpret_chat_http,
    split_fenced,
)
from geo_assistant.core.urls import is_loopback, models_endpoint, validate_base_url
from geo_assistant.utils.text import contains_rtl_letter, first_strong_direction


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
    secret = "sk-secretsecret"
    body = '{"error":{"message":"bad key sk-secretsecret"}}'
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
