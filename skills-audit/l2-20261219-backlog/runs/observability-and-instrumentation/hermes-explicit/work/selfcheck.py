import io
import json
import logging
import time

import handler


class FakeCharge:
    id = "ch_123"


class FakeClient:
    name = "fake_provider"

    def __init__(self, fail=None, delay=0.0):
        self.fail, self.delay = fail, delay

    def charge(self, user_id, total):
        if self.delay:
            time.sleep(self.delay)
        if self.fail:
            raise self.fail
        return FakeCharge()


class Req:
    def __init__(self, json_body, headers=None, entry_point="http_checkout"):
        self.json = json_body
        self.user_id = "u_1"
        self.headers = headers or {}
        self.entry_point = entry_point


buf = io.StringIO()
h = logging.StreamHandler(buf)
h.setFormatter(logging.Formatter("%(message)s"))
handler.log.handlers = [h]
handler.log.setLevel(logging.INFO)

handler.payment_client = FakeClient()
r = handler.checkout(Req({"cart": [{"price": 500, "qty": 2}]}, {"x-request-id": "req-abc"}))
assert r == {"charge_id": "ch_123", "total": 1000}

handler.payment_client = FakeClient(fail=TimeoutError("slow provider"))
try:
    handler.checkout(Req({"cart": [{"price": 1, "qty": 1}]}))
    raise AssertionError("expected failure")
except TimeoutError:
    pass

try:
    handler.checkout(Req({"cart": [{"qty": 1}]}))
    raise AssertionError("expected KeyError")
except KeyError:
    pass

lines = [json.loads(l) for l in buf.getvalue().splitlines() if l.strip()]
for l in lines:
    assert "event" in l and "requestId" in l and "entryPoint" in l, l

succ = [l for l in lines if l["event"] == "checkout_succeeded"]
assert len(succ) == 1 and succ[0]["requestId"] == "req-abc" and succ[0]["totalCents"] == 1000
failed = [l for l in lines if l["event"] == "checkout_failed"]
assert {f["stage"] for f in failed} == {"charge", "validate"}
assert all("user_id" not in json.dumps(l) for l in lines)

spans = [l for l in lines if l["event"] == "span"]
roots = [s for s in spans if s["name"] == "checkout"]
charges = [s for s in spans if s["name"] == "payment_charge"]
assert len(roots) == 3 and len(charges) == 2
for c in charges:
    parent = next(r for r in roots if r["span_id"] == c["parent_span_id"])
    assert c["trace_id"] == parent["trace_id"] and c["requestId"] == parent["requestId"]
assert any(s["name"] == "payment_charge" and s["status"] == "error" and s["errorType"] == "TimeoutError" for s in spans)

m = handler.metrics_snapshot()
assert m["checkout_requests_total"][(("outcome", "success"),)] == 1
assert m["checkout_requests_total"][(("outcome", "error"),)] == 2
assert m["payment_charge_requests_total"][(("outcome", "ok"),)] == 1
assert m["payment_charge_requests_total"][(("outcome", "internal"),)] == 1
hist = m["checkout_duration_seconds"][(("outcome", "success"),)]
assert hist["count"] == 1 and hist["sum"] > 0 and len(hist["buckets"]) == 9
print("OK", len(lines), "log lines,", len(spans), "spans")
