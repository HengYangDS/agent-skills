"""Synchronous JSON client for the Example v1 API."""

import json
import random
import re
import socket
import ssl
import time
from collections.abc import Mapping
from contextlib import closing
from datetime import timezone
from email.utils import parsedate_to_datetime
from http.client import (
    HTTPS_PORT,
    HTTPException,
    HTTPResponse,
    HTTPSConnection,
    IncompleteRead,
)
from threading import TIMEOUT_MAX
from typing import NoReturn, TypeAlias
from urllib.parse import quote, urlencode, urlsplit

JSON: TypeAlias = str | int | float | bool | None | list["JSON"] | dict[str, "JSON"]

_IDEMPOTENT = {"GET", "HEAD", "OPTIONS", "PUT", "DELETE"}
_METHODS = _IDEMPOTENT | {"POST", "PATCH"}
_RETRY_STATUSES = {408, 429, 500, 502, 503, 504}
_MAX_WAIT = 60.0
_MAX_BYTES = 8 * 1024 * 1024


class APIError(Exception):
    """Base class for failures calling the API."""


class TransportError(APIError):
    """The connection, TLS handshake or HTTP exchange failed."""


class APITimeoutError(TransportError):
    """A socket operation timed out."""


class InvalidResponseError(APIError):
    """The success response exceeds the size limit or contains invalid JSON."""


class HTTPError(APIError):
    def __init__(self, status_code: int, retry_after: float | None = None):
        self.status_code = status_code
        self.retry_after = retry_after
        super().__init__(f"API returned HTTP {status_code}")


class AuthenticationError(HTTPError):
    """The API rejected the credentials or denied access (401 or 403)."""


class RateLimitError(HTTPError):
    """The API limited the request (429). retry_after is in seconds, if known."""


class ServerError(HTTPError):
    """The API returned a 5xx response."""


def _retry_after(value: str | None) -> float | None:
    if not value:
        return None
    value = value.strip()
    if value.isascii() and value.isdecimal():
        return float(value)
    try:
        deadline = parsedate_to_datetime(value)
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)
        return max(0.0, deadline.timestamp() - time.time())
    except (ValueError, OverflowError, OSError):
        return None


def _reject_constant(value: str) -> NoReturn:
    raise InvalidResponseError("Invalid JSON number")


def _decode(response: HTTPResponse) -> JSON:
    status = response.status
    if not 200 <= status < 300:
        delay = _retry_after(response.getheader("Retry-After"))
        if status == 429:
            raise RateLimitError(status, delay)
        if status in (401, 403):
            raise AuthenticationError(status, delay)
        if 500 <= status < 600:
            raise ServerError(status, delay)
        raise HTTPError(status, delay)

    raw = response.read(_MAX_BYTES + 1)
    if len(raw) > _MAX_BYTES:
        raise InvalidResponseError(f"Response exceeds {_MAX_BYTES} bytes")
    if response.length:
        raise IncompleteRead(raw, response.length)
    if not raw:
        return None
    try:
        return json.loads(raw, parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        raise InvalidResponseError("Expected a JSON response") from None


class APIClient:
    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = "https://api.example.com/v1",
        timeout: float = 10.0,
        max_retries: int = 3,
    ) -> None:
        if not isinstance(api_key, str) or not re.fullmatch(r"[!-~]+", api_key):
            raise ValueError("API key must contain visible ASCII characters only")
        if type(timeout) not in (int, float) or not 0 < timeout <= TIMEOUT_MAX:
            raise ValueError("Expected a positive, finite socket timeout in seconds")
        if type(max_retries) is not int or max_retries < 0:
            raise ValueError("max_retries must be a non-negative integer")
        base = urlsplit(base_url)
        if (
            base.scheme != "https"
            or not base.hostname
            or base.port == 0
            or base.username is not None
            or any(char in base_url for char in "?#\\")
            or not base_url.isascii()
            or not base_url.isprintable()
            or " " in base_url
        ):
            raise ValueError("Expected an HTTPS base URL without credentials or query")
        self._host = base.hostname
        self._port = base.port or HTTPS_PORT
        self._prefix = base.path.rstrip("/")
        self._key = api_key
        self._timeout = timeout
        self._max_retries = max_retries
        self._tls = ssl.create_default_context()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, object] | None = None,
        json_body: JSON = None,
    ) -> JSON:
        """Send a relative, unescaped path and return parsed JSON or None."""
        method = method.upper()
        if method not in _METHODS:
            raise ValueError("Unsupported HTTP method")
        if (
            not path.isprintable()
            or not path
            or path.startswith("//")
            or urlsplit(path).scheme
            or any(char in path for char in "?#\\")
            or {".", ".."}.intersection(path.split("/"))
        ):
            raise ValueError("Expected a relative path; use params for queries")
        target = f"{self._prefix}/{quote(path.lstrip('/'))}"
        if params:
            target += "?" + urlencode(params, doseq=True)
        headers = {"X-API-Key": self._key, "Accept": "application/json"}
        body = None
        if json_body is not None:
            if method not in {"POST", "PUT", "PATCH"}:
                raise ValueError("JSON bodies require POST, PUT or PATCH")
            body = json.dumps(json_body, allow_nan=False).encode("utf-8")
            headers["Content-Type"] = "application/json"

        remaining = self._max_retries if method in _IDEMPOTENT else 0
        backoff = 0.5
        while True:
            retry_after = 0.0
            try:
                connection = HTTPSConnection(
                    self._host, self._port, timeout=self._timeout, context=self._tls
                )
                with closing(connection):
                    connection.request(method, target, body, headers)
                    with connection.getresponse() as response:
                        return _decode(response)
            except HTTPError as error:
                retry_after = error.retry_after or 0.0
                if (
                    not remaining
                    or error.status_code not in _RETRY_STATUSES
                    or retry_after > _MAX_WAIT
                ):
                    raise
            except (OSError, HTTPException) as error:
                transient = isinstance(
                    error, (ConnectionError, TimeoutError, IncompleteRead)
                ) or (
                    isinstance(error, socket.gaierror)
                    and error.errno == socket.EAI_AGAIN
                )
                if not remaining or not transient:
                    if isinstance(error, TimeoutError):
                        raise APITimeoutError("API request timed out") from None
                    raise TransportError(
                        f"API transport failed: {type(error).__name__}"
                    ) from None

            time.sleep(max(retry_after, random.uniform(backoff / 2, backoff)))
            backoff = min(_MAX_WAIT, backoff * 2)
            remaining -= 1
