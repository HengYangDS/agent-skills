"""Self-check for client.py against a local HTTP server. Run: python3 -m unittest test_client"""

import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import client


class Handler(BaseHTTPRequestHandler):
    script: list = []  # (status, headers, body, delay) per request, consumed in order
    seen: list = []

    def _serve(self):
        length = int(self.headers.get("Content-Length") or 0)
        Handler.seen.append((self.command, self.path, self.headers, self.rfile.read(length)))
        status, headers, body, delay = Handler.script.pop(0)
        time.sleep(delay)
        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _serve

    def log_message(self, *args):
        pass


class ClientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}/v1"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        Handler.script, Handler.seen = [], []
        self.sleeps = []

    def make(self, **kw):
        kw.setdefault("timeout", 2.0)
        return client.APIClient("k-123", base_url=self.base, _sleep=self.sleeps.append, **kw)

    def test_auth_header_params_and_json(self):
        Handler.script = [(200, {"Content-Type": "application/json"}, b'{"id": 1}', 0)]
        out = self.make().post("/items", params={"q": "a b", "skip": None}, json={"x": 1})
        self.assertEqual(out, {"id": 1})
        method, path, headers, body = Handler.seen[0]
        self.assertEqual((method, path, body), ("POST", "/v1/items?q=a+b", b'{"x":1}'))
        self.assertEqual(headers["X-API-Key"], "k-123")

    def test_429_honours_retry_after_then_succeeds(self):
        Handler.script = [(429, {"Retry-After": "3"}, b"", 0), (200, {}, b"[]", 0)]
        self.assertEqual(self.make().post("/items", json={}), [])  # 429 retries even for POST
        self.assertEqual(self.sleeps, [3.0])

    def test_retry_after_above_cap_raises_immediately(self):
        Handler.script = [(429, {"Retry-After": "120"}, b'{"message": "slow down"}', 0)]
        with self.assertRaises(client.RateLimitError) as cm:
            self.make(max_retry_after=60).get("/items")
        self.assertEqual((cm.exception.retry_after, cm.exception.status), (120.0, 429))
        self.assertIn("slow down", str(cm.exception))
        self.assertEqual(self.sleeps, [])

    def test_5xx_backoff_for_get_until_exhausted(self):
        Handler.script = [(503, {}, b"", 0)] * 3
        with self.assertRaises(client.ServerError):
            self.make(max_retries=2, backoff_base=1.0).get("/items")
        self.assertEqual(len(Handler.seen), 3)
        self.assertTrue(0 <= self.sleeps[0] <= 1.0 and 0 <= self.sleeps[1] <= 2.0)

    def test_5xx_not_retried_for_post(self):
        Handler.script = [(500, {}, b"", 0)]
        with self.assertRaises(client.ServerError):
            self.make().post("/items", json={})
        self.assertEqual(len(Handler.seen), 1)

    def test_typed_client_errors_not_retried(self):
        for status, exc in [(400, client.BadRequestError), (401, client.AuthenticationError),
                            (404, client.NotFoundError), (409, client.APIError)]:
            Handler.script, Handler.seen = [(status, {}, b'{"error": {"message": "nope"}}', 0)], []
            with self.assertRaises(exc) as cm:
                self.make().get("/items/1")
            self.assertEqual((cm.exception.status, cm.exception.body), (status, {"error": {"message": "nope"}}))
            self.assertEqual(len(Handler.seen), 1)

    def test_timeout_is_typed(self):
        Handler.script = [(200, {}, b"{}", 1.0)]
        with self.assertRaises(client.APITimeoutError):
            self.make(timeout=0.2, max_retries=0).get("/slow")

    def test_cross_origin_redirect_refused(self):
        Handler.script = [(302, {"Location": "https://evil.example.net/steal"}, b"", 0)]
        with self.assertRaises(client.APIError) as cm:
            self.make().get("/items")
        self.assertEqual(cm.exception.status, 302)

    def test_config_validation(self):
        with self.assertRaises(ValueError):
            client.APIClient("k", base_url="http://api.example.com/v1")
        with self.assertRaises(ValueError):
            client.APIClient("")
        with self.assertRaises(ValueError):
            self.make().get("https://evil.example.net/x")

    def test_retry_after_http_date(self):
        self.assertEqual(client._parse_retry_after("Wed, 21 Oct 2015 07:28:00 GMT"), 0.0)
        self.assertIsNone(client._parse_retry_after("soon"))


if __name__ == "__main__":
    unittest.main()
