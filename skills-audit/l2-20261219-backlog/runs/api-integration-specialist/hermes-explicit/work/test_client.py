import json
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from client import (
    APIClient,
    APIConnectionError,
    APITimeoutError,
    AuthError,
    NotFoundError,
    RateLimitError,
    ServerError,
)


class Stub(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, responses):
        super().__init__(("127.0.0.1", 0), Handler)
        self.responses = list(responses)
        self.requests = []


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._handle()

    def do_POST(self):
        self._handle()

    def do_DELETE(self):
        self._handle()

    def _handle(self):
        server = self.server
        server.requests.append(
            {"method": self.command, "path": self.path, "headers": dict(self.headers)}
        )
        status, headers, body, *rest = server.responses.pop(0)
        delay = rest[0] if rest else 0
        if delay:
            time.sleep(delay)
        data = b"" if body is None else (
            body.encode() if isinstance(body, str) else json.dumps(body).encode()
        )
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if data:
            self.wfile.write(data)

    def log_message(self, *args):
        pass


def serve(responses):
    server = Stub(responses)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class ClientTest(unittest.TestCase):
    def setUp(self):
        self.sleeps = []
        self.server = None

    def tearDown(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()

    def client(self, responses, **kwargs):
        self.server = serve(responses)
        kwargs.setdefault("sleep", self.sleeps.append)
        kwargs.setdefault("base_delay", 0.01)
        kwargs.setdefault("max_delay", 2)
        return APIClient(
            api_key="k-123",
            base_url="http://127.0.0.1:%d/v1" % self.server.server_address[1],
            **kwargs,
        )

    def test_get_sends_auth_header_and_query(self):
        c = self.client([(200, {}, {"ok": True})])
        self.assertEqual(c.get("/users/1", params={"q": "a b", "skip": None}), {"ok": True})
        req = self.server.requests[0]
        self.assertEqual(req["headers"].get("Authorization"), "Bearer k-123")
        self.assertEqual(req["path"], "/v1/users/1?q=a+b")

    def test_204_returns_none(self):
        c = self.client([(204, {}, None)])
        self.assertIsNone(c.delete("/users/1"))

    def test_401_is_auth_error_and_not_retried(self):
        c = self.client([(401, {}, {"error": "bad key"})])
        with self.assertRaises(AuthError) as cm:
            c.get("/me")
        self.assertEqual(cm.exception.status, 401)
        self.assertEqual(cm.exception.body, {"error": "bad key"})
        self.assertEqual(len(self.server.requests), 1)

    def test_404_is_not_found(self):
        c = self.client([(404, {}, {"error": "missing"})])
        with self.assertRaises(NotFoundError):
            c.get("/nope")

    def test_429_honours_retry_after_then_succeeds(self):
        c = self.client(
            [(429, {"Retry-After": "3"}, {"error": "slow down"}), (200, {}, {"ok": 1})],
            max_delay=10,
        )
        self.assertEqual(c.get("/items"), {"ok": 1})
        self.assertEqual(self.sleeps, [3.0])
        self.assertEqual(len(self.server.requests), 2)

    def test_429_without_header_raises_rate_limit_after_retries(self):
        c = self.client([(429, {}, {"error": "slow"})] * 3, max_retries=2)
        with self.assertRaises(RateLimitError) as cm:
            c.get("/items")
        self.assertIsNone(cm.exception.retry_after)
        self.assertEqual(len(self.server.requests), 3)
        self.assertEqual(len(self.sleeps), 2)
        self.assertEqual(len(set(self.sleeps)), 2)  # backoff grew

    def test_retry_after_longer_than_max_delay_is_not_slept(self):
        c = self.client([(429, {"Retry-After": "60"}, {})], max_retries=3, max_delay=5)
        with self.assertRaises(RateLimitError) as cm:
            c.get("/items")
        self.assertEqual(cm.exception.retry_after, 60.0)
        self.assertEqual(self.sleeps, [])
        self.assertEqual(len(self.server.requests), 1)

    def test_retry_after_http_date_is_parsed(self):
        later = time.strftime(
            "%a, %d %b %Y %H:%M:%S GMT", time.gmtime(time.time() + 4)
        )
        c = self.client(
            [(429, {"Retry-After": later}, {}), (200, {}, {"ok": 1})], max_delay=10
        )
        c.get("/items")
        self.assertAlmostEqual(self.sleeps[0], 4.0, delta=1.5)

    def test_500_on_get_is_retried(self):
        c = self.client([(500, {}, {"e": 1}), (200, {}, {"ok": 1})])
        self.assertEqual(c.get("/x"), {"ok": 1})
        self.assertEqual(len(self.server.requests), 2)

    def test_500_on_post_is_not_retried(self):
        c = self.client([(500, {}, {"e": 1})])
        with self.assertRaises(ServerError):
            c.post("/x", json={"a": 1})
        self.assertEqual(len(self.server.requests), 1)

    def test_post_sends_json_body(self):
        c = self.client([(201, {}, {"id": 7})])
        self.assertEqual(c.post("/x", json={"a": 1}), {"id": 7})
        req = self.server.requests[0]
        self.assertEqual(req["headers"].get("Content-Type"), "application/json")

    def test_timeout_is_retried_then_typed(self):
        c = self.client([(200, {}, {}, 0.3)] * 2, timeout=0.05, max_retries=1)
        with self.assertRaises(APITimeoutError):
            c.get("/slow")
        self.assertEqual(len(self.server.requests), 2)

    def test_connection_error_is_typed(self):
        server = serve([])
        port = server.server_address[1]
        server.shutdown()
        server.server_close()
        c = APIClient(
            api_key="k", base_url="http://127.0.0.1:%d/v1" % port, max_retries=0
        )
        with self.assertRaises(APIConnectionError):
            c.get("/x")

    def test_missing_api_key_rejected(self):
        with self.assertRaises(ValueError):
            APIClient(api_key="")

    def test_non_json_error_body_kept_as_text(self):
        c = self.client([(400, {}, "plain failure")])
        with self.assertRaises(Exception) as cm:
            c.get("/x")
        self.assertEqual(cm.exception.body, "plain failure")
        self.assertEqual(cm.exception.status, 400)


if __name__ == "__main__":
    unittest.main()
