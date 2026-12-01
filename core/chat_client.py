"""Asynchronous chat completion through QgsNetworkAccessManager.

The API key is sent as a bearer token and is not written to the log.
"""

import json
from urllib.parse import urlparse

from qgis.core import Qgis, QgsMessageLog, QgsNetworkAccessManager
from qgis.PyQt.QtCore import QByteArray, QObject, QTimer, QUrl, pyqtSignal
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest

from .connection_test import _reply_error, _status_code, _transport_token
from .http_interpret import redact_secret
from .i18n import text
from .notices import GENERATION_TIMEOUT_S, generation_timeout_message
from .reply_text import interpret_chat_http
from .urls import models_endpoint, validate_base_url

LOG_TAG = "Geo Assistant"
_TIMEOUT_MS = GENERATION_TIMEOUT_S * 1000


def code_system() -> str:
    """System instruction whose explanation language follows the interface."""
    return text("system.code")


def expression_system() -> str:
    """System instruction for one QGIS expression."""
    return text("system.expression")


def processing_system() -> str:
    """System instruction that may only cite installed algorithm ids."""
    return text("system.processing")


class ChatClient(QObject):
    """POST one non-streaming chat completion and return its text."""

    finished = pyqtSignal(bool, str, str)
    progressed = pyqtSignal(float, str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._reply: QNetworkReply | None = None
        self._api_key = ""
        self._notice: tuple[object, ...] | None = None
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._on_timeout)

    def start(
        self, base_url: str, api_key: str, model: str, user_text: str, system_text: str
    ) -> None:
        """Start one completion. A previous request from this object is aborted."""
        self.abort()
        self._notice = None
        self._api_key = api_key
        error = validate_base_url(base_url)
        if error:
            self._notice = ("url", base_url)
            self._finish_now(False, error, "")
            return
        if not model.strip():
            self._fail("chat.no_model")
            return
        if not user_text.strip():
            self._fail("chat.no_prompt")
            return
        endpoint = _chat_endpoint(base_url)
        request = QNetworkRequest(QUrl(endpoint))
        request.setTransferTimeout(_TIMEOUT_MS)
        request.setHeader(
            QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json"
        )
        request.setRawHeader(b"Accept", b"application/json")
        request.setHeader(QNetworkRequest.KnownHeaders.UserAgentHeader, "GeoAssistant")
        request.setAttribute(
            QNetworkRequest.Attribute.RedirectPolicyAttribute,
            QNetworkRequest.RedirectPolicy.NoLessSafeRedirectPolicy,
        )
        request.setAttribute(
            QNetworkRequest.Attribute.CacheLoadControlAttribute,
            QNetworkRequest.CacheLoadControl.AlwaysNetwork,
        )
        if api_key:
            request.setRawHeader(b"Authorization", b"Bearer " + api_key.encode("utf-8"))
        manager = QgsNetworkAccessManager.instance()
        if manager is None:
            self._fail("chat.no_network")
            return
        payload = {
            "model": model.strip(),
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system_text},
                {"role": "user", "content": user_text},
            ],
        }
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        reply = manager.post(request, QByteArray(raw))
        self._reply = reply
        reply.finished.connect(self._on_finished)
        reply.uploadProgress.connect(self._on_upload)
        reply.downloadProgress.connect(self._on_download)
        self._timer.start(_TIMEOUT_MS)
        host = urlparse(endpoint).hostname or ""
        QgsMessageLog.logMessage(
            text("log.generate", host=host), LOG_TAG, Qgis.MessageLevel.Info
        )

    def abort(self) -> None:
        """Drop the current reply without delivering its result."""
        self._timer.stop()
        reply = self._reply
        self._reply = None
        self._api_key = ""
        if reply is None:
            return
        for signal, slot in (
            (reply.finished, self._on_finished),
            (reply.uploadProgress, self._on_upload),
            (reply.downloadProgress, self._on_download),
        ):
            try:
                signal.disconnect(slot)
            except TypeError:
                pass
        reply.abort()
        reply.deleteLater()

    def _on_timeout(self) -> None:
        if self._reply is None:
            return
        self.abort()
        self._notice = ("timeout",)
        self.finished.emit(False, generation_timeout_message(), "")

    def _on_upload(self, sent: int, total: int) -> None:
        if self.sender() is not self._reply or total <= 0:
            return
        if sent < total:
            self.progressed.emit(sent / total, "progress.send")
            return
        self.progressed.emit(-1.0, "progress.wait")

    def _on_download(self, received: int, total: int) -> None:
        if self.sender() is not self._reply:
            return
        if total > 0:
            self.progressed.emit(min(1.0, received / total), "progress.receive")
        elif received > 0:
            self.progressed.emit(-1.0, "progress.receive")

    def _fail(self, key: str) -> None:
        self._notice = ("key", key)
        self._finish_now(False, text(key), "")

    def _finish_now(self, ok: bool, message: str, content: str) -> None:
        self._api_key = ""
        self.finished.emit(ok, message, content)

    def _on_finished(self) -> None:
        self._timer.stop()
        reply = self.sender()
        if not isinstance(reply, QNetworkReply) or reply is not self._reply:
            return
        self._reply = None
        status = _status_code(reply)
        transport = _transport_token(_reply_error(reply))
        body = bytes(reply.readAll())[:1_000_000].decode("utf-8", errors="replace")
        api_key = self._api_key
        self._api_key = ""
        reply.deleteLater()
        safe = redact_secret(body, api_key)
        self._notice = ("http", status, transport, safe)
        ok, message, content = interpret_chat_http(status, safe, transport, "")
        level = Qgis.MessageLevel.Info if ok else Qgis.MessageLevel.Warning
        QgsMessageLog.logMessage(
            text("log.generate_result", status=status, transport=transport),
            LOG_TAG,
            level,
        )
        self.finished.emit(ok, message, content)

    def last_message(self) -> str | None:
        """Render the latest generation status in the active language."""
        notice = self._notice
        if notice is None:
            return None
        if notice[0] == "timeout":
            return generation_timeout_message()
        if notice[0] == "key":
            return text(str(notice[1]))
        if notice[0] == "url":
            return validate_base_url(str(notice[1])) or text("status.need_connection")
        if notice[0] != "http":
            return None
        _kind, status, transport, safe = notice
        _ok, message, _content = interpret_chat_http(
            status if isinstance(status, int) else None,
            str(safe),
            transport if isinstance(transport, str) else None,
            "",
        )
        return message


def _chat_endpoint(base_url: str) -> str:
    base = models_endpoint(base_url)
    base = base.removesuffix("/models")
    return base + "/chat/completions"
