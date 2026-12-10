"""Load and save each tab's model connection.

The API key is stored with QgsAuthManager. If that store is unavailable, the
user is asked before the key is written to QgsSettings. The key is never logged.
"""

from dataclasses import dataclass, field

from qgis.core import Qgis, QgsApplication, QgsAuthManager, QgsMessageLog, QgsSettings
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QMessageBox, QWidget

from ..ui.bidi import message_label_qss, ui_layout_direction
from .i18n import text
from .urls import normalize_base_url

LOG_TAG = "Geo Assistant"
PROFILE_CODE = "code"
PROFILE_EXPRESSION = "expression"
PROFILE_PROCESSING = "processing"
_PROFILE_IDS = (PROFILE_CODE, PROFILE_EXPRESSION, PROFILE_PROCESSING)
_LEGACY_URL = "geo_assistant/base_url"
_LEGACY_MODEL = "geo_assistant/model"
_LEGACY_KEY = "geo_assistant/api_key"


@dataclass
class Profile:
    """One saved connection. The key is omitted from repr."""

    profile_id: str
    base_url: str
    model: str
    api_key: str = field(default="", repr=False)
    key_storage: str = "none"


@dataclass
class ProfileDraft:
    """Values taken from one connection form, before they are stored."""

    profile_id: str
    base_url: str
    model: str
    api_key: str = field(default="", repr=False)


def unlock_secrets_if_needed() -> None:
    """Ask for the QGIS master password only when an encrypted key exists."""
    auth = _auth()
    if auth is None or auth.isDisabled() or auth.masterPasswordIsSet():
        return
    settings = QgsSettings()
    needs_password = False
    for profile_id in _PROFILE_IDS:
        if _text(settings, _flag_key(profile_id)) == "auth":
            needs_password = True
            break
    if needs_password:
        auth.setMasterPassword(True)


def load_profile(profile_id: str) -> Profile:
    """Read one tab's connection, falling back to the old single connection."""
    settings = QgsSettings()
    flag = _text(settings, _flag_key(profile_id))
    url = _text(settings, _url_key(profile_id))
    model = _text(settings, _model_key(profile_id))
    storage, api_key = _read_stored_key(settings, profile_id, flag)
    if flag == "" and url == "":
        url = _text(settings, _LEGACY_URL)
    if flag == "" and model == "":
        model = _text(settings, _LEGACY_MODEL)
    if flag == "" and api_key == "":
        legacy_key = _text(settings, _LEGACY_KEY)
        if legacy_key:
            api_key = legacy_key
            storage = "settings"
    return Profile(profile_id, url, model, api_key, storage or "none")


def save_profile(
    draft: ProfileDraft,
    parent: QWidget | None,
    *,
    allow_plain: bool | None = None,
) -> str:
    """Store one connection. Return a catalog warning key, or an empty string."""
    settings = QgsSettings()
    settings.setValue(_url_key(draft.profile_id), normalize_base_url(draft.base_url))
    settings.setValue(_model_key(draft.profile_id), draft.model.strip())
    warning = _save_key(settings, draft, parent, allow_plain=allow_plain)
    _clear_legacy_if_saved(settings)
    return warning


def save_profile_to_all(draft: ProfileDraft, parent: QWidget | None) -> str:
    """Copy one connection onto Code, Expression, and Processing tabs.

    The plain-key confirmation appears at most once. Returns a catalog warning
    key or an empty string.
    """
    warning = ""
    allow_plain: bool | None = None
    for profile_id in _PROFILE_IDS:
        copy = ProfileDraft(
            profile_id,
            draft.base_url,
            draft.model,
            draft.api_key,
        )
        result = save_profile(copy, parent, allow_plain=allow_plain)
        if result == "key.not_saved":
            return result
        if result == "key.saved_plain":
            allow_plain = True
            warning = result
        elif result and not warning:
            warning = result
    return warning


def profile_ids() -> tuple[str, ...]:
    """Return the three work-tab profile ids."""
    return _PROFILE_IDS


def _save_key(
    settings: QgsSettings,
    draft: ProfileDraft,
    parent: QWidget | None,
    *,
    allow_plain: bool | None = None,
) -> str:
    secret_key = _secret_key(draft.profile_id)
    plain_key = _plain_key(draft.profile_id)
    flag_key = _flag_key(draft.profile_id)
    api_key = draft.api_key.strip()
    if api_key == "":
        _clear_auth(secret_key)
        settings.remove(plain_key)
        settings.setValue(flag_key, "none")
        return ""
    if _store_auth(secret_key, api_key):
        settings.remove(plain_key)
        settings.setValue(flag_key, "auth")
        return ""
    if allow_plain is False:
        return "key.not_saved"
    if allow_plain is not True and not _ask_plain_storage(parent):
        return "key.not_saved"
    settings.setValue(plain_key, api_key)
    settings.setValue(flag_key, "settings")
    QgsMessageLog.logMessage(
        text("key.log_plain"),
        LOG_TAG,
        Qgis.MessageLevel.Warning,
    )
    return "key.saved_plain"


def _read_stored_key(
    settings: QgsSettings,
    profile_id: str,
    flag: str,
) -> tuple[str, str]:
    if flag == "auth":
        loaded = _load_auth(_secret_key(profile_id))
        if loaded is None:
            return "auth_locked", ""
        return "auth", loaded
    if flag == "settings":
        return "settings", _text(settings, _plain_key(profile_id))
    if flag == "none":
        return "none", ""
    return "", ""


def _clear_legacy_if_saved(settings: QgsSettings) -> None:
    saved = [_text(settings, _flag_key(profile_id)) for profile_id in _PROFILE_IDS]
    if all(saved):
        settings.remove(_LEGACY_URL)
        settings.remove(_LEGACY_MODEL)
        settings.remove(_LEGACY_KEY)


def _store_auth(key: str, value: str) -> bool:
    auth = _auth()
    if auth is None or auth.isDisabled():
        return False
    if not auth.masterPasswordIsSet() and not auth.setMasterPassword(True):
        return False
    return bool(auth.storeAuthSetting(key, value, True))


def _clear_auth(key: str) -> None:
    auth = _auth()
    if auth is None or auth.isDisabled() or not auth.masterPasswordIsSet():
        return
    if auth.existsAuthSetting(key):
        auth.removeAuthSetting(key)


def _load_auth(key: str) -> str | None:
    auth = _auth()
    if auth is None or auth.isDisabled() or not auth.masterPasswordIsSet():
        return None
    if not auth.existsAuthSetting(key):
        return ""
    value = auth.authSetting(key, "", True)
    if value is None:
        return ""
    return str(value)


def _ask_plain_storage(parent: QWidget | None) -> bool:
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setWindowTitle(text("dialog.key.title"))
    box.setLayoutDirection(ui_layout_direction())
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setStyleSheet(message_label_qss(box))
    box.setText(text("dialog.key.body"))
    accept = box.addButton(text("dialog.key.save"), QMessageBox.ButtonRole.AcceptRole)
    box.addButton(text("dialog.key.skip"), QMessageBox.ButtonRole.RejectRole)
    box.exec()
    return box.clickedButton() is accept


def _auth() -> QgsAuthManager | None:
    if QgsApplication.instance() is None:
        return None
    return QgsApplication.authManager()


def _text(settings: QgsSettings, key: str) -> str:
    value = settings.value(key, "")
    if value is None:
        return ""
    return str(value).strip()


def _url_key(profile_id: str) -> str:
    return f"geo_assistant/{profile_id}/base_url"


def _model_key(profile_id: str) -> str:
    return f"geo_assistant/{profile_id}/model"


def _flag_key(profile_id: str) -> str:
    return f"geo_assistant/{profile_id}/key_storage"


def _secret_key(profile_id: str) -> str:
    return f"geo_assistant/{profile_id}/api_key"


def _plain_key(profile_id: str) -> str:
    return f"geo_assistant/{profile_id}/api_key_plain"
