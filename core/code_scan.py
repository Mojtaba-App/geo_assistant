"""Flag risky Python before it is run in QGIS.

The scan reads the syntax tree only. It is not a sandbox.
"""

import ast

_SYSTEM_CALLS = {"system", "popen", "spawn", "execl", "execv"}
_FILE_CALLS = {"remove", "unlink", "rmtree", "rmdir", "removedirs"}
_DYNAMIC_CALLS = {"eval", "exec", "compile", "__import__"}
_LAYER_CALLS = {
    "startEditing",
    "commitChanges",
    "deleteFeature",
    "deleteFeatures",
    "deleteSelectedFeatures",
    "changeAttributeValue",
    "changeAttributeValues",
    "changeGeometry",
    "addFeature",
    "addFeatures",
    "updateFeature",
    "truncate",
    "dataProvider",
}
_NETWORK_MODULES = {"socket", "urllib", "requests", "http", "ftplib"}
_SYSTEM_MODULES = {"subprocess", "shutil", "ctypes"}
_DYNAMIC_MODULES = {"importlib"}


def scan_code(source: str) -> list[str]:
    """Return Persian warnings. A syntax error is the only item when parsing fails."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        line = exc.lineno or 1
        return [f"خطای نحوی در خط {line}. کد را اصلاح کنید و دوباره اجرا کنید."]
    found: list[str] = []
    seen: set[str] = set()

    def add(message: str) -> None:
        if message not in seen:
            seen.add(message)
            found.append(message)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            _scan_call(node, add)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            _scan_import(node, add)
    return found


def _scan_call(node: ast.Call, add) -> None:
    name = _call_name(node)
    if name in _SYSTEM_CALLS:
        add("فراخوانی فرمان سیستم دیده شد. این بررسی جعبهٔ امن نیست.")
    if name in _FILE_CALLS:
        add("حذف فایل یا پوشه دیده شد.")
    if name in _DYNAMIC_CALLS:
        add("eval، exec یا import پویا دیده شد.")
    if name in _LAYER_CALLS:
        add("تغییر یا حذف دادهٔ لایه دیده شد. بهتر است روی یک کپی کار کنید.")
    if name == "open" and _open_writes(node):
        add("نوشتن در فایل دیده شد.")


def _scan_import(node: ast.Import | ast.ImportFrom, add) -> None:
    modules = _imported_modules(node)
    if modules & _SYSTEM_MODULES:
        add("فراخوانی فرمان سیستم دیده شد. این بررسی جعبهٔ امن نیست.")
    if modules & _NETWORK_MODULES:
        add("دسترسی شبکه دیده شد.")
    if modules & _DYNAMIC_MODULES:
        add("eval، exec یا import پویا دیده شد.")


def _call_name(node: ast.Call) -> str:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _open_writes(node: ast.Call) -> bool:
    if len(node.args) < 2 or not isinstance(node.args[1], ast.Constant):
        return False
    mode = node.args[1].value
    if not isinstance(mode, str):
        return False
    return any(flag in mode for flag in ("w", "a", "x", "+"))


def _imported_modules(node: ast.Import | ast.ImportFrom) -> set[str]:
    if isinstance(node, ast.Import):
        return {alias.name.split(".")[0] for alias in node.names}
    if not node.module:
        return set()
    return {node.module.split(".")[0]}
