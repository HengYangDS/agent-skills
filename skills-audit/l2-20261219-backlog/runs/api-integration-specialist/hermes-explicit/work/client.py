"""Stdlib-only REST client for https://api.example.com/v1.

API-key auth, retries with exponential backoff, 429/Retry-After handling,
per-request timeouts and typed errors.
"""

from __future__ import annotations

import email.utils
import json as _json
import random
import socket
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE_URL = "https://api.example.com/v1"
IDEMPOTENT = frozenset({"GET", "HEAD", "PUT", "DELETE", "OPTIONS"})


class APIError(Exception):
    """Base for every error raised by APIClient."""

    def __init__(self, message, *, status=None, body=None, retry_after=None):
        super().__init__(message)
        self.status = status
        self.body = body
        self.retry_after = retry_after


class APIConnectionError(APIError):
    """Network failure before a response arrived."""


class APITimeoutError(APIConnectionError):
    """The request exceeded its timeout."""


class HTTPError(APIError):
    """The server answered with a non-2xx status."""


class AuthError(HTTPError):
    """401 or 403."""


class NotFoundError(HTTPError):
    """404."""


class RateLimitError(HTTPError):
    """429, after retries were exhausted or Retry-After exceeded max_delay."""


class ClientError(HTTPError):
    """Other 4xx."""


class ServerError(HTTPError):
    """5xx."""


def _error_for(status, body, retry_after=None):
    message = "HTTP %d" % status
    if isinstance(body, dict):
        detail = body.get("error") or body.get("message")
        if detail:
            message = "%s: %s" % (message, detail)
    elif body:
        message = "%s: %s" % (message, str(body)[:200])
    cls = (
        AuthError if status in (401, 403)
        else NotFoundError if status == 404
        else RateLimitError if status == 429
        else ServerError if status >= 500
        else ClientError
    )
    return cls(message, status=status, body=body, retry_after=retry_after)


def _parse_retry_after(value):
    if value is None:
        return None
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
    return max(0.0, when.timestamp() - time.time())


class APIClient:
    def __init__(
        self,
        api_key,
        base_url=DEFAULT_BASE_URL,
        *,
        timeout=30.0,
        max_retries=3,
        base_delay=0.5,
        max_delay=30.0,
        auth_header="Authorization",
        auth_scheme="Bearer ",
        user_agent="example-api-client/1.0",
        sleep=time.sleep,
    ):
        if not api_key:
            raise ValueError("api_key is required")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.auth_header = auth_header
        self.auth_scheme = auth_scheme
        self.user_agent = user_agent
        self._sleep = sleep

    def get(self, path, *, params=None):
        return self.request("GET", path, params=params)

    def post(self, path, *, json=None, params=None):
        return self.request("POST", path, json=json, params=params)

    def put(self, path, *, json=None, params=None):
        return self.request("PUT", path, json=json, params=params)

    def delete(self, path, *, params=None):
        return self.request("DELETE", path, params=params)

    def request(self, method, path, *, params=None, json=None):
        url = self.base_url + "/" + path.lstrip("/")
        if params:
            query = urllib.parse.urlencode(
                {k: v for k, v in params.items() if v is not None}
            )
            if query:
                url += "?" + query
        data = None
        headers = {
            "Accept": "application/json",
            "User-Agent": self.user_agent,
            self.auth_header: self.auth_scheme + self.api_key,
        }
        if json is not None:
            data = _json.dumps(json).encode("utf-8")
            headers["Content-Type"] = "application/json"
        idempotent = method.upper() in IDEMPOTENT

        for attempt in range(self.max_retries + 1):
            last = attempt == self.max_retries
            try:
                req = urllib.request.Request(url, data=data, headers=headers, method=method)
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read()
                if not raw:
                    return None
                try:
                    return _json.loads(raw)
                except ValueError:
                    return raw.decode("utf-8", "replace")
            except urllib.error.HTTPError as exc:
                status = exc.code
                body = self._read_error_body(exc)
                retry_after = _parse_retry_after(exc.headers.get("Retry-After"))
                err = _error_for(status, body, retry_after)
                if not self._retryable(status, retry_after, idempotent) or last:
                    raise err from None
                if status == 429 and retry_after is not None:
                    if retry_after > self.max_delay:
                        raise err from None
                    delay = retry_after
                else:
                    delay = self._backoff(attempt)
                self._sleep(delay)
            except (socket.timeout, TimeoutError) as exc:
                if last or not idempotent:
                    raise APITimeoutError(
                        "request timed out after %ss" % self.timeout
                    ) from exc
                self._sleep(self._backoff(attempt))
            except urllib.error.URLError as exc:
                if not idempotent:
                    if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                        raise APITimeoutError(
                            "request timed out after %ss" % self.timeout
                        ) from exc
                    raise APIConnectionError("connection failed: %s" % exc.reason) from exc
                if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                    if last:
                        raise APITimeoutError(
                            "request timed out after %ss" % self.timeout
                        ) from exc
                elif last:
                    raise APIConnectionError("connection failed: %s" % exc.reason) from exc
                self._sleep(self._backoff(attempt))

    def _read_error_body(self, exc):
        try:
            raw = exc.read()
        except Exception:
            return None
        if not raw:
            return None
        try:
            return _json.loads(raw)
        except ValueError:
            return raw.decode("utf-8", "replace")

    def _retryable(self, status, retry_after, idempotent):
        if status == 429:
            return True
        if status == 503 and retry_after is not None:
            return True
        return status >= 500 and idempotent

    def _backoff(self, attempt):
        base = min(self.max_delay, self.base_delay * (2 ** attempt))
        return random.uniform(base / 2, base)
