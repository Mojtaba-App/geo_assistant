"""Asynchronous chat completion through QgsNetworkAccessManager.

The API key is sent as a bearer token and is not written to the log.
"""

import json
from urllib.parse import urlparse

from qgis.core import Qgis, QgsMessageLog, QgsNetworkAccessManager
from qgis.PyQt.QtCore import QByteArray, QObject, QUrl, pyqtSignal
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest

from .connection_test import _reply_error, _status_code, _transport_token
from .reply_text import interpret_chat_http
from .urls import models_endpoint, validate_base_url

LOG_TAG = "Geo Assistant"
_TIMEOUT_MS = 90000

CODE_SYSTEM = (
    "You write PyQGIS for the QGIS Python console. "
    "The code may use iface and qgis.core. "
    "Return exactly one python fenced block, then a short Persian explanation. "
    "Do not suggest deleting files."
)
EXPRESSION_SYSTEM = (
    "You write one QGIS expression. "
    "Return the expression in one text fenced block, then a short Persian explanation. "
    "Do not return Python."
)


class ChatClient(QObject):
    """POST one non-streaming chat completion and return its text."""

    finished = pyqtSignal(bool, str, str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._reply: QNetworkReply | None = None
        self._api_key = ""

    def start(
        self, base_url: str, api_key: str, model: str, user_text: str, system_text: str
    ) -> None:
        """Start one completion. A previous request from this object is aborted."""
        self.abort()
        self._api_key = api_key
        error = validate_base_url(base_url)
        if error:
            self._finish_now(False, error, "")
            return
        if not model.strip():
            self._finish_now(False, "نام مدل این تب را وارد کنید.", "")
            return
        if not user_text.strip():
            self._finish_now(False, "متن درخواست را بنویسید.", "")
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
            self._finish_now(False, "دسترسی شبکه‌ی QGIS در دسترس نیست.", "")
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
        host = urlparse(endpoint).hostname or ""
        QgsMessageLog.logMessage(
            f"درخواست تولید به {host}", LOG_TAG, Qgis.MessageLevel.Info
        )

    def abort(self) -> None:
        """Drop the current reply without delivering its result."""
        reply = self._reply
        self._reply = None
        self._api_key = ""
        if reply is None:
            return
        try:
            reply.finished.disconnect(self._on_finished)
        except TypeError:
            pass
        reply.abort()
        reply.deleteLater()

    def _finish_now(self, ok: bool, message: str, content: str) -> None:
        self._api_key = ""
        self.finished.emit(ok, message, content)

    def _on_finished(self) -> None:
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
        ok, message, content = interpret_chat_http(status, body, transport, api_key)
        level = Qgis.MessageLevel.Info if ok else Qgis.MessageLevel.Warning
        QgsMessageLog.logMessage(
            f"نتیجهٔ تولید: وضعیت={status} انتقال={transport}",
            LOG_TAG,
            level,
        )
        self.finished.emit(ok, message, content)


def _chat_endpoint(base_url: str) -> str:
    base = models_endpoint(base_url)
    base = base.removesuffix("/models")
    return base + "/chat/completions"
