import json
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import client as c


class Script:
    """Responses to serve in order; each is (status, headers, body, delay)."""

    def __init__(self):
        self.items = []
        self.requests = []

    def push(self, status=200, body=None, headers=None, delay=0.0):
        self.items.append((status, headers or {}, body, delay))


@pytest.fixture
def server():
    script = Script()

    class Handler(BaseHTTPRequestHandler):
        def _handle(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b""
            script.requests.append(
                {"method": self.command, "path": self.path, "headers": dict(self.headers), "body": body}
            )
            status, headers, payload, delay = script.items.pop(0)
            if delay:
                time.sleep(delay)
            raw = payload if isinstance(payload, bytes) else (
                b"" if payload is None else json.dumps(payload).encode()
            )
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            for k, v in headers.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        do_GET = do_POST = do_PUT = do_DELETE = _handle

        def log_message(self, *args):
            pass

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    yield script, f"http://127.0.0.1:{httpd.server_address[1]}/v1"
    httpd.shutdown()


def make(base_url, sleeps=None, **kw):
    sleeps = sleeps if sleeps is not None else []
    return c.Client("secret", base_url=base_url, sleep=sleeps.append, **kw), sleeps


def test_get_sends_key_and_params(server):
    script, url = server
    script.push(body={"ok": True})
    cli, _ = make(url)
    assert cli.get("items/1", {"q": "a b", "none": None}) == {"ok": True}
    req = script.requests[0]
    assert req["path"] == "/v1/items/1?q=a+b"
    lowered = {k.lower(): v for k, v in req["headers"].items()}
    assert lowered["x-api-key"] == "secret"


def test_post_json(server):
    script, url = server
    script.push(status=201, body={"id": 7})
    cli, _ = make(url)
    assert cli.post("items", {"name": "x"}) == {"id": 7}
    req = script.requests[0]
    assert req["method"] == "POST"
    assert json.loads(req["body"]) == {"name": "x"}
    assert req["headers"]["Content-Type"] == "application/json"


def test_429_honours_retry_after_then_succeeds(server):
    script, url = server
    script.push(429, {"error": {"message": "slow down"}}, {"Retry-After": "2"})
    script.push(body={"ok": 1})
    cli, sleeps = make(url)
    assert cli.get("x") == {"ok": 1}
    assert sleeps == [2.0]


def test_429_retry_after_http_date(server):
    script, url = server
    script.push(429, {"message": "slow"}, {"Retry-After": "Wed, 21 Oct 2015 07:28:00 GMT"})
    script.push(body={"ok": 1})
    cli, sleeps = make(url)
    assert cli.get("x") == {"ok": 1}
    assert sleeps == [0.0]


def test_429_exhausted_raises_rate_limit(server):
    script, url = server
    for _ in range(3):
        script.push(429, {"message": "slow"}, {"Retry-After": "0"})
    cli, sleeps = make(url, max_retries=2)
    with pytest.raises(c.RateLimitError) as exc:
        cli.get("x")
    assert exc.value.status == 429
    assert exc.value.retry_after == 0.0
    assert "slow" in str(exc.value)
    assert len(sleeps) == 2


def test_long_retry_after_gives_up_immediately(server):
    script, url = server
    script.push(429, {}, {"Retry-After": "3600"})
    cli, sleeps = make(url, max_retry_after=60)
    with pytest.raises(c.RateLimitError):
        cli.get("x")
    assert sleeps == []
    assert len(script.requests) == 1


def test_500_retried_for_get(server):
    script, url = server
    script.push(503, {"message": "down"})
    script.push(body={"ok": 1})
    cli, sleeps = make(url, backoff_factor=0.5)
    assert cli.get("x") == {"ok": 1}
    assert len(sleeps) == 1 and 0.5 <= sleeps[0] <= 1.0


def test_500_not_retried_for_post(server):
    script, url = server
    script.push(500, {"message": "boom"})
    cli, sleeps = make(url)
    with pytest.raises(c.ServerError):
        cli.post("x", {})
    assert sleeps == [] and len(script.requests) == 1


def test_typed_client_errors_not_retried(server):
    script, url = server
    for status, cls in [(400, c.ValidationError), (401, c.AuthenticationError),
                        (403, c.PermissionDeniedError), (404, c.NotFoundError),
                        (422, c.ValidationError)]:
        script.push(status, {"message": "m", "status": status})
        cli, sleeps = make(url)
        with pytest.raises(cls) as exc:
            cli.get("x")
        assert exc.value.status == status and sleeps == []


def test_timeout_raises_typed_error(server):
    script, url = server
    script.push(body={"ok": 1}, delay=0.5)
    cli, sleeps = make(url, timeout=0.05, max_retries=0)
    with pytest.raises((c.APITimeoutError, c.APIConnectionError)):
        cli.get("x")


def test_connection_error_typed():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    cli, sleeps = make(f"http://127.0.0.1:{port}/v1", max_retries=1, backoff_factor=0)
    with pytest.raises(c.APIConnectionError):
        cli.get("x")
    assert len(sleeps) == 1


def test_invalid_json_typed(server):
    script, url = server
    script.push(200, b"not json")
    cli, _ = make(url)
    with pytest.raises(c.InvalidResponseError):
        cli.get("x")


def test_empty_body_returns_none(server):
    script, url = server
    script.push(204, None)
    cli, _ = make(url)
    assert cli.request("DELETE", "x") is None


def test_empty_key_rejected():
    with pytest.raises(ValueError):
        c.Client("")
