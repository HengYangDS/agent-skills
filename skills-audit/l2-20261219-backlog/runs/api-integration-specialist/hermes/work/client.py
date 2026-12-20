"""Dependency-free client for the example.com v1 REST API.

Authentication uses an API key sent in a header (X-API-Key by default).
Retries use exponential backoff with jitter and honour 429 Retry-After.
"""

from __future__ import annotations

import email.utils
import json
import random
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any, Callable, Mapping, Optional

__all__ = [
    "Client",
    "APIError",
    "ValidationError",
    "AuthenticationError",
    "PermissionDeniedError",
    "NotFoundError",
    "RateLimitError",
    "ServerError",
    "APIConnectionError",
    "APITimeoutError",
    "InvalidResponseError",
]

DEFAULT_BASE_URL = "https://api.example.com/v1"
_IDEMPOTENT = frozenset({"GET", "HEAD", "PUT", "DELETE"})
_MAX_ERROR_BODY = 8192


class APIError(Exception):
    """Base error for every failed API call."""

    def __init__(self, message: str, *, status: Optional[int] = None, body: Any = None):
        super().__init__(message)
        self.status = status
        self.body = body


class ValidationError(APIError):
    """400 or 422: the request was rejected as invalid."""


class AuthenticationError(APIError):
    """401: the API key is missing or invalid."""


class PermissionDeniedError(APIError):
    """403: the key is valid but not allowed to do this."""


class NotFoundError(APIError):
    """404: the resource does not exist."""


class RateLimitError(APIError):
    """429: too many requests. retry_after is seconds from Retry-After, if given."""

    def __init__(self, message: str, *, status: int = 429, body: Any = None,
                 retry_after: Optional[float] = None):
        super().__init__(message, status=status, body=body)
        self.retry_after = retry_after


class ServerError(APIError):
    """5xx: the server failed."""


class APIConnectionError(APIError):
    """The connection could not be established or was dropped."""


class APITimeoutError(APIError):
    """The request exceeded the configured timeout."""


class InvalidResponseError(APIError):
    """The server sent a success response that could not be decoded."""


_STATUS_ERRORS = {
    400: ValidationError,
    401: AuthenticationError,
    403: PermissionDeniedError,
    404: NotFoundError,
    422: ValidationError,
}


def _parse_retry_after(value: Optional[str]) -> Optional[float]:
    if not value:
        return None
    value = value.strip()
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when is None:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return max(0.0, (when - datetime.now(timezone.utc)).total_seconds())


def _error_message(raw: str) -> str:
    try:
        parsed = json.loads(raw)
    except ValueError:
        return raw.strip()[:500] or "empty error body"
    if isinstance(parsed, dict):
        err = parsed.get("error")
        if isinstance(err, dict) and isinstance(err.get("message"), str):
            return err["message"]
        for key in ("message", "detail"):
            if isinstance(parsed.get(key), str):
                return parsed[key]
        if isinstance(err, str):
            return err
    return "empty error body"


class Client:
    """Synchronous client for https://api.example.com/v1.

    Retries: 429 on any method, and 5xx or connection failures on idempotent
    methods (GET, HEAD, PUT, DELETE), up to max_retries times.
    """

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 10.0,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
        max_backoff: float = 30.0,
        max_retry_after: float = 60.0,
        api_key_header: str = "X-API-Key",
        user_agent: str = "example-api-client/1.0",
        sleep: Callable[[float], None] = time.sleep,
    ):
        if not api_key:
            raise ValueError("api_key must not be empty")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._max_retries = max_retries
        self._backoff_factor = backoff_factor
        self._max_backoff = max_backoff
        self._max_retry_after = max_retry_after
        self._api_key_header = api_key_header
        self._user_agent = user_agent
        self._sleep = sleep

    def get(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Any:
        return self.request("GET", path, params=params)

    def post(self, path: str, json_body: Any = None) -> Any:
        return self.request("POST", path, json_body=json_body)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Mapping[str, Any]] = None,
        json_body: Any = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Any:
        method = method.upper()
        url = self._build_url(path, params)
        data = None if json_body is None else json.dumps(json_body).encode("utf-8")
        request_headers = {
            "Accept": "application/json",
            "User-Agent": self._user_agent,
            self._api_key_header: self._api_key,
        }
        if data is not None:
            request_headers["Content-Type"] = "application/json"
        if headers:
            request_headers.update(headers)

        attempt = 0
        while True:
            req = urllib.request.Request(url, data=data, headers=request_headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                    return self._decode(resp)
            except urllib.error.HTTPError as e:
                err: APIError = self._error_from_response(e)
                retryable = isinstance(err, RateLimitError) or (
                    isinstance(err, ServerError) and method in _IDEMPOTENT
                )
                if not retryable or attempt >= self._max_retries:
                    raise err from e
                if isinstance(err, RateLimitError) and err.retry_after is not None:
                    delay = err.retry_after
                    if delay > self._max_retry_after:
                        raise err from e
                else:
                    delay = self._backoff(attempt)
            except (urllib.error.URLError, socket.timeout, TimeoutError) as e:
                reason = getattr(e, "reason", e)
                if isinstance(reason, (socket.timeout, TimeoutError)):
                    err = APITimeoutError(f"{method} {path} timed out after {self._timeout}s")
                else:
                    err = APIConnectionError(f"{method} {path} failed: {reason}")
                if method not in _IDEMPOTENT or attempt >= self._max_retries:
                    raise err from e
                delay = self._backoff(attempt)

            self._sleep(delay)
            attempt += 1

    def _build_url(self, path: str, params: Optional[Mapping[str, Any]]) -> str:
        url = f"{self._base_url}/{urllib.parse.quote(path.lstrip('/'), safe='/:@')}"
        if params:
            query = urllib.parse.urlencode(
                {k: v for k, v in params.items() if v is not None}, doseq=True
            )
            if query:
                url = f"{url}?{query}"
        return url

    def _backoff(self, attempt: int) -> float:
        base = min(self._max_backoff, self._backoff_factor * (2 ** attempt))
        return base + random.uniform(0, self._backoff_factor)

    @staticmethod
    def _decode(resp: Any) -> Any:
        raw = resp.read()
        if not raw:
            return None
        text = raw.decode("utf-8", errors="replace")
        content_type = resp.headers.get("Content-Type", "")
        try:
            return json.loads(text)
        except ValueError:
            if "json" in content_type.lower():
                raise InvalidResponseError(
                    "response declared JSON but could not be decoded", status=resp.status, body=text[:500]
                ) from None
            return text

    @staticmethod
    def _error_from_response(e: urllib.error.HTTPError) -> APIError:
        status = e.code
        try:
            raw = e.read(_MAX_ERROR_BODY).decode("utf-8", errors="replace")
        except Exception:
            raw = ""
        message = _error_message(raw)
        try:
            body: Any = json.loads(raw) if raw else None
        except ValueError:
            body = raw
        prefix = f"HTTP {status}: "
        if status == 429:
            retry_after = _parse_retry_after(e.headers.get("Retry-After") if e.headers else None)
            return RateLimitError(prefix + message, status=status, body=body, retry_after=retry_after)
        if status >= 500:
            return ServerError(prefix + message, status=status, body=body)
        cls = _STATUS_ERRORS.get(status, APIError)
        return cls(prefix + message, status=status, body=body)
