"""Dependency-free REST client for the api.example.com v1 API.

Features: API-key authentication, per-request timeouts (including the total
body-read deadline), exponential backoff with full jitter for idempotent
requests and 429s, Retry-After handling (seconds or HTTP-date), and typed
exceptions for every failure mode.
"""

from __future__ import annotations

import email.utils
import http.client
import json as jsonlib
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

DEFAULT_BASE_URL = "https://api.example.com/v1"
API_KEY_ENV = "EXAMPLE_API_KEY"

IDEMPOTENT_METHODS = frozenset({"GET", "HEAD", "PUT", "DELETE", "OPTIONS"})
LOOPBACK_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
ERROR_BODY_LIMIT = 64 * 1024
_READ_CHUNK = 64 * 1024


class APIClientError(Exception):
    """Base class for every error raised by APIClient."""

    def __init__(self, message: str, *, url: str | None = None, method: str | None = None):
        super().__init__(message)
        self.url = url
        self.method = method


class APIConnectionError(APIClientError):
    """The connection could not be established or was dropped mid-response."""


class APITimeoutError(APIClientError):
    """Connecting, sending or reading the response took longer than the timeout."""

    def __init__(
        self,
        message: str,
        *,
        url: str | None = None,
        method: str | None = None,
        timeout: float | None = None,
    ):
        super().__init__(message, url=url, method=method)
        self.timeout = timeout


class APIDecodeError(APIClientError):
    """A 2xx response body was not valid JSON."""


class ResponseTooLargeError(APIClientError):
    """The response body exceeded max_response_bytes and was abandoned."""


class APIError(APIClientError):
    """The server answered with a non-2xx HTTP status."""

    def __init__(
        self,
        status: int,
        body: Any,
        *,
        headers: Mapping[str, str] | None = None,
        url: str | None = None,
        method: str | None = None,
        retry_after: float | None = None,
        detail: str | None = None,
    ):
        self.status = status
        self.body = body
        self.headers = dict(headers or {})
        self.retry_after = retry_after
        summary = _body_message(body) or (detail or "")
        message = f"{method} {url} returned HTTP {status}"
        if summary:
            message += f": {summary}"
        super().__init__(message, url=url, method=method)


class AuthenticationError(APIError):
    """HTTP 401 or 403: the API key is missing, invalid or lacks permission."""


class BadRequestError(APIError):
    """HTTP 400 or 422: the request was rejected as invalid."""


class NotFoundError(APIError):
    """HTTP 404."""


class RateLimitError(APIError):
    """HTTP 429. `retry_after` is the parsed Retry-After header, if any."""


class ServerError(APIError):
    """HTTP 5xx."""


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Follow same-origin redirects only; never forward the API key elsewhere."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old = urllib.parse.urlsplit(req.full_url)
        new = urllib.parse.urlsplit(newurl)
        if (old.scheme, old.netloc) != (new.scheme, new.netloc):
            raise urllib.error.HTTPError(
                req.full_url, code, f"refusing cross-origin redirect to {newurl}", headers, fp
            )
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _body_message(body: Any) -> str:
    if isinstance(body, dict):
        err = body.get("error")
        if isinstance(err, dict):
            for key in ("message", "detail", "code"):
                if isinstance(err.get(key), str):
                    return err[key]
        if isinstance(err, str):
            return err
        for key in ("message", "detail"):
            if isinstance(body.get(key), str):
                return body[key]
    if isinstance(body, str):
        return body.strip()[:200]
    return ""


def _parse_retry_after(value: str | None) -> float | None:
    """Parse Retry-After as delay-seconds or an HTTP-date; None if unparseable."""
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return max(0.0, (when - datetime.now(timezone.utc)).total_seconds())


def _decode_json(body: bytes) -> tuple[bool, Any]:
    if not body:
        return True, None
    try:
        return True, jsonlib.loads(body)
    except (jsonlib.JSONDecodeError, UnicodeDecodeError):
        return False, None


class APIClient:
    """Synchronous client for the example.com v1 API.

    Instances hold no mutable per-request state, so one client can be shared
    across threads.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 10.0,
        max_retries: int = 3,
        backoff_base: float = 0.5,
        backoff_max: float = 30.0,
        max_retry_after: float = 60.0,
        api_key_header: str = "X-API-Key",
        user_agent: str = "example-api-client/1.0",
        max_response_bytes: int = 10 * 1024 * 1024,
        _sleep: Callable[[float], None] = time.sleep,
        _rng: random.Random | None = None,
    ):
        if api_key is None:
            api_key = os.environ.get(API_KEY_ENV)
        if not api_key:
            raise ValueError(f"api_key is required: pass api_key=... or set {API_KEY_ENV}")
        if not api_key_header:
            raise ValueError("api_key_header must be a non-empty header name")

        parts = urllib.parse.urlsplit(base_url)
        if parts.scheme != "https" and not (
            parts.scheme == "http" and parts.hostname in LOOPBACK_HOSTS
        ):
            raise ValueError("base_url must use https (plain http is allowed only for loopback hosts)")
        if parts.username or parts.password:
            raise ValueError("base_url must not contain credentials")
        if not parts.hostname:
            raise ValueError("base_url must include a host")
        if parts.query or parts.fragment:
            raise ValueError("base_url must not include a query or fragment")

        if timeout <= 0:
            raise ValueError("timeout must be positive")
        if max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if backoff_base < 0 or backoff_max < 0 or max_retry_after < 0:
            raise ValueError("backoff and retry-after limits must be >= 0")
        if max_response_bytes <= 0:
            raise ValueError("max_response_bytes must be positive")

        self._api_key = api_key
        self.api_key_header = api_key_header
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_base = backoff_base
        self.backoff_max = backoff_max
        self.max_retry_after = max_retry_after
        self.user_agent = user_agent
        self.max_response_bytes = max_response_bytes
        self._sleep = _sleep
        self._rng = _rng or random.Random()
        self._opener = urllib.request.build_opener(_SafeRedirectHandler())

    # -- public API ---------------------------------------------------------

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
        timeout: float | None = None,
    ) -> Any:
        """Send one request and return the parsed JSON body (None if empty).

        `json` is serialized as the request body. `path` is relative to
        base_url. Raises a subclass of APIClientError on failure.
        """
        method = method.upper()
        url = self._build_url(path, params)
        request_timeout = self.timeout if timeout is None else timeout
        data = (
            None
            if json is None
            else jsonlib.dumps(json, separators=(",", ":")).encode("utf-8")
        )
        request_headers = self._request_headers(data is not None, headers)

        attempt = 0
        while True:
            try:
                body = self._send_once(
                    method, url, data=data, headers=request_headers, timeout=request_timeout
                )
            except (APIError, APIConnectionError, APITimeoutError) as exc:
                if attempt >= self.max_retries or not self._should_retry(method, exc):
                    raise
                retry_after = exc.retry_after if isinstance(exc, APIError) else None
                if retry_after is not None:
                    if retry_after > self.max_retry_after:
                        raise
                    delay = retry_after
                else:
                    ceiling = min(self.backoff_max, self.backoff_base * (2**attempt))
                    delay = self._rng.uniform(0.0, ceiling)
                self._sleep(delay)
                attempt += 1
                continue
            return self._decode(method, url, body)

    def get(self, path: str, **kwargs: Any) -> Any:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> Any:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> Any:
        return self.request("PUT", path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> Any:
        return self.request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> Any:
        return self.request("DELETE", path, **kwargs)

    # -- internals ----------------------------------------------------------

    def _build_url(self, path: str, params: Mapping[str, Any] | None) -> str:
        if not isinstance(path, str) or not path:
            raise ValueError("path must be a non-empty string")
        if "://" in path or path.startswith("//"):
            raise ValueError("path must be relative to base_url")
        url = f"{self.base_url}/{path.lstrip('/')}"
        if params:
            items = [(k, v) for k, v in params.items() if v is not None]
            if items:
                url += "?" + urllib.parse.urlencode(items, doseq=True)
        return url

    def _request_headers(
        self, has_body: bool, extra: Mapping[str, str] | None
    ) -> dict[str, str]:
        headers = {
            "Accept": "application/json",
            "User-Agent": self.user_agent,
            self.api_key_header: self._api_key,
        }
        if has_body:
            headers["Content-Type"] = "application/json"
        if extra:
            by_lower = {name.lower(): name for name in headers}
            for name, value in extra.items():
                existing = by_lower.get(name.lower())
                if existing is not None:
                    del headers[existing]
                headers[name] = value
        return headers

    @staticmethod
    def _should_retry(method: str, exc: Exception) -> bool:
        # 429 means the server did not process the request, so any method may retry.
        if isinstance(exc, RateLimitError):
            return True
        # A 5xx or a dropped connection after a non-idempotent request might
        # have already taken effect, so those are retried only for idempotent methods.
        if isinstance(exc, ServerError) or isinstance(exc, (APIConnectionError, APITimeoutError)):
            return method in IDEMPOTENT_METHODS
        return False

    def _send_once(
        self,
        method: str,
        url: str,
        *,
        data: bytes | None,
        headers: Mapping[str, str],
        timeout: float,
    ) -> bytes:
        request = urllib.request.Request(url, data=data, headers=dict(headers), method=method)
        deadline = time.monotonic() + timeout
        try:
            response = self._opener.open(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            try:
                body = self._read_body(exc, method, url, ERROR_BODY_LIMIT, deadline)
            except APIClientError:
                body = b""
            finally:
                exc.close()
            raise self._error_from_status(
                method, url, exc.code, exc.headers, body, detail=exc.reason
            ) from None
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, TimeoutError):
                raise APITimeoutError(
                    f"{method} {url} timed out after {timeout}s",
                    url=url,
                    method=method,
                    timeout=timeout,
                ) from exc
            raise APIConnectionError(
                f"{method} {url} failed to connect: {exc.reason}", url=url, method=method
            ) from exc
        except TimeoutError as exc:
            raise APITimeoutError(
                f"{method} {url} timed out after {timeout}s",
                url=url,
                method=method,
                timeout=timeout,
            ) from exc
        except (OSError, http.client.HTTPException) as exc:
            raise APIConnectionError(
                f"{method} {url} failed to connect: {exc}", url=url, method=method
            ) from exc

        try:
            return self._read_body(response, method, url, self.max_response_bytes, deadline)
        finally:
            response.close()

    def _read_body(
        self, fp: Any, method: str, url: str, limit: int, deadline: float
    ) -> bytes:
        chunks: list[bytes] = []
        total = 0
        while True:
            if time.monotonic() > deadline:
                raise APITimeoutError(
                    f"{method} {url} timed out while reading the response body",
                    url=url,
                    method=method,
                )
            try:
                chunk = fp.read(_READ_CHUNK)
            except TimeoutError as exc:
                raise APITimeoutError(
                    f"{method} {url} timed out while reading the response body",
                    url=url,
                    method=method,
                ) from exc
            except (OSError, http.client.HTTPException) as exc:
                raise APIConnectionError(
                    f"{method} {url} connection dropped while reading the response: {exc}",
                    url=url,
                    method=method,
                ) from exc
            if not chunk:
                break
            total += len(chunk)
            if total > limit:
                raise ResponseTooLargeError(
                    f"{method} {url} response body exceeded {limit} bytes",
                    url=url,
                    method=method,
                )
            chunks.append(chunk)
        return b"".join(chunks)

    def _error_from_status(
        self,
        method: str,
        url: str,
        status: int,
        headers: Any,
        body: bytes,
        *,
        detail: str | None = None,
    ) -> APIError:
        ok, parsed = _decode_json(body)
        payload: Any = parsed if ok else (body.decode("utf-8", "replace") if body else None)
        retry_after = _parse_retry_after(headers.get("Retry-After") if headers else None)
        common = dict(
            headers=dict(headers.items()) if headers else {},
            url=url,
            method=method,
            retry_after=retry_after,
            detail=detail,
        )
        if status in (401, 403):
            return AuthenticationError(status, payload, **common)
        if status in (400, 422):
            return BadRequestError(status, payload, **common)
        if status == 404:
            return NotFoundError(status, payload, **common)
        if status == 429:
            return RateLimitError(status, payload, **common)
        if 500 <= status <= 599:
            return ServerError(status, payload, **common)
        return APIError(status, payload, **common)

    @staticmethod
    def _decode(method: str, url: str, body: bytes) -> Any:
        if not body:
            return None
        try:
            return jsonlib.loads(body)
        except (jsonlib.JSONDecodeError, UnicodeDecodeError) as exc:
            raise APIDecodeError(
                f"{method} {url} returned a body that is not valid JSON",
                url=url,
                method=method,
            ) from exc
