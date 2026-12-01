"""Asynchronous connection test through QgsNetworkAccessManager.

The request follows the QGIS proxy and SSL settings. Certificate checks stay
enabled. The API key is sent as a bearer token and is not written to the log.
"""

from urllib.parse import urlparse

from qgis.core import Qgis, QgsMessageLog, QgsNetworkAccessManager
from qgis.PyQt.QtCore import QObject, QTimer, QUrl, pyqtSignal
from qgis.PyQt.QtNetwork import QNetworkReply, QNetworkRequest

from .http_interpret import interpret_models_http, redact_secret
from .i18n import text
from .notices import CONNECTION_TIMEOUT_S, connection_timeout_message
from .urls import models_endpoint, validate_base_url

LOG_TAG = "Geo Assistant"
_TIMEOUT_MS = CONNECTION_TIMEOUT_S * 1000
_BODY_LIMIT = 1_000_000


class ConnectionTester(QObject):
    """GET ``/models`` and report a Persian result on the main thread."""

    finished = pyqtSignal(bool, str, object)
    progressed = pyqtSignal(float, str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._reply: QNetworkReply | None = None
        self._api_key = ""
        self._notice: tuple[object, ...] | None = None
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._on_timeout)

    def start(self, base_url: str, api_key: str) -> None:
        """Start one test. A previous test from this object is aborted."""
        self.abort()
        self._notice = None
        self._api_key = api_key
        error = validate_base_url(base_url)
        if error:
            self._api_key = ""
            self.finished.emit(False, error, [])
            return
        endpoint = models_endpoint(base_url)
        request = QNetworkRequest(QUrl(endpoint))
        request.setTransferTimeout(_TIMEOUT_MS)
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
            self._api_key = ""
            self.finished.emit(False, text("chat.no_network"), [])
            return
        reply = manager.get(request)
        self._reply = reply
        reply.finished.connect(self._on_finished)
        reply.downloadProgress.connect(self._on_download)
        self._timer.start(_TIMEOUT_MS)
        host = urlparse(endpoint).hostname or ""
        QgsMessageLog.logMessage(
            text("log.test", host=host), LOG_TAG, Qgis.MessageLevel.Info
        )

    def abort(self) -> None:
        """Drop the current reply without delivering its result."""
        self._timer.stop()
        reply = self._reply
        self._reply = None
        self._api_key = ""
        if reply is None:
            return
        try:
            reply.finished.disconnect(self._on_finished)
        except TypeError:
            pass
        try:
            reply.downloadProgress.disconnect(self._on_download)
        except TypeError:
            pass
        reply.abort()
        reply.deleteLater()

    def _on_timeout(self) -> None:
        if self._reply is None:
            return
        self.abort()
        self._notice = ("timeout",)
        self.finished.emit(False, connection_timeout_message(), [])

    def _on_download(self, received: int, total: int) -> None:
        if self.sender() is not self._reply:
            return
        if total > 0:
            self.progressed.emit(min(1.0, received / total), "progress.models")
        elif received > 0:
            self.progressed.emit(-1.0, "progress.models")

    def _on_finished(self) -> None:
        self._timer.stop()
        reply = self.sender()
        if not isinstance(reply, QNetworkReply) or reply is not self._reply:
            return
        self._reply = None
        status = _status_code(reply)
        transport = _transport_token(_reply_error(reply))
        body = bytes(reply.readAll())[:_BODY_LIMIT].decode("utf-8", errors="replace")
        api_key = self._api_key
        self._api_key = ""
        reply.deleteLater()
        safe = redact_secret(body, api_key)
        self._notice = ("http", status, transport, safe)
        ok, message, model_ids = interpret_models_http(status, safe, transport, "")
        level = Qgis.MessageLevel.Info if ok else Qgis.MessageLevel.Warning
        QgsMessageLog.logMessage(
            text("log.test_result", status=status, transport=transport),
            LOG_TAG,
            level,
        )
        self.finished.emit(ok, message, model_ids)

    def last_message(self) -> str | None:
        """Render the latest test result in the active language."""
        notice = self._notice
        if notice is None:
            return None
        if notice[0] == "timeout":
            return connection_timeout_message()
        if notice[0] != "http":
            return None
        _kind, status, transport, safe = notice
        _ok, message, _models = interpret_models_http(
            status if isinstance(status, int) else None,
            str(safe),
            transport if isinstance(transport, str) else None,
            "",
        )
        return message


def _status_code(reply: QNetworkReply) -> int | None:
    raw = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
    if raw in (None, ""):
        return None
    try:
        status = int(raw)
    except (TypeError, ValueError):
        return None
    if status <= 0:
        return None
    return status


def _reply_error(reply: QNetworkReply) -> QNetworkReply.NetworkError:
    network_error = getattr(reply, "networkError", None)
    if callable(network_error):
        return network_error()
    return reply.error()


def _transport_token(error: QNetworkReply.NetworkError) -> str | None:
    if error == QNetworkReply.NetworkError.NoError:
        return None
    tokens = {
        QNetworkReply.NetworkError.OperationCanceledError: "canceled",
        QNetworkReply.NetworkError.TimeoutError: "timeout",
        QNetworkReply.NetworkError.ConnectionRefusedError: "refused",
        QNetworkReply.NetworkError.RemoteHostClosedError: "refused",
        QNetworkReply.NetworkError.HostNotFoundError: "dns",
        QNetworkReply.NetworkError.UnknownNetworkError: "dns",
        QNetworkReply.NetworkError.NetworkSessionFailedError: "dns",
        QNetworkReply.NetworkError.TemporaryNetworkFailureError: "dns",
        QNetworkReply.NetworkError.SslHandshakeFailedError: "ssl",
        QNetworkReply.NetworkError.AuthenticationRequiredError: "auth",
        QNetworkReply.NetworkError.ContentAccessDenied: "auth",
        QNetworkReply.NetworkError.ContentNotFoundError: "not_found",
        QNetworkReply.NetworkError.TooManyRedirectsError: "redirect",
        QNetworkReply.NetworkError.ProxyConnectionRefusedError: "proxy",
        QNetworkReply.NetworkError.ProxyNotFoundError: "proxy",
        QNetworkReply.NetworkError.UnknownServerError: "server",
        QNetworkReply.NetworkError.InternalServerError: "server",
        QNetworkReply.NetworkError.ServiceUnavailableError: "server",
    }
    return tokens.get(error, "other")
