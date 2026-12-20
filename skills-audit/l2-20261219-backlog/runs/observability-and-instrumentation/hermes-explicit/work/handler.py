"""Checkout handler with structured logs, metrics and trace spans.

Stdlib only. Logs are one JSON object per line on the `checkout` logger
(event name + fields + requestId + entryPoint). Metrics are in-process
counters/histograms with bounded labels. Spans are exported as
`event=span` log records carrying trace_id / span_id / parent_span_id.
"""

import json
import logging
import sys
import threading
import time
import uuid
from contextlib import contextmanager

log = logging.getLogger("checkout")
if not log.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(logging.Formatter("%(message)s"))
    log.addHandler(_h)
log.setLevel(logging.INFO)

DURATION_BUCKETS = (0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)


def _log(level, event, **fields):
    log.log(level, json.dumps({"event": event, **fields}, separators=(",", ":"), default=str))


class _Metric:
    def __init__(self, name):
        self.name = name
        self._lock = threading.Lock()
        self.series = {}

    def _series(self, labels, init):
        key = tuple(sorted(labels.items()))
        with self._lock:
            if key not in self.series:
                self.series[key] = init()
            return self.series[key]


class Counter(_Metric):
    def add(self, labels, value=1):
        s = self._series(labels, lambda: [0.0])
        with self._lock:
            s[0] += value

    def snapshot(self):
        return {labels: s[0] for labels, s in self.series.items()}


class Histogram(_Metric):
    def observe(self, labels, seconds):
        s = self._series(labels, lambda: [0, 0.0, [0] * (len(DURATION_BUCKETS) + 1)])
        with self._lock:
            s[0] += 1
            s[1] += seconds
            for i, b in enumerate(DURATION_BUCKETS):
                if seconds <= b:
                    s[2][i] += 1
                    break
            else:
                s[2][-1] += 1

    def snapshot(self):
        return {
            labels: {"count": s[0], "sum": s[1], "buckets": list(s[2])}
            for labels, s in self.series.items()
        }


METRICS = {
    "checkout_requests_total": Counter("checkout_requests_total"),
    "checkout_duration_seconds": Histogram("checkout_duration_seconds"),
    "payment_charge_requests_total": Counter("payment_charge_requests_total"),
    "payment_charge_duration_seconds": Histogram("payment_charge_duration_seconds"),
}


def metrics_snapshot():
    return {name: m.snapshot() for name, m in METRICS.items()}


@contextmanager
def _span(name, request_id, entry_point, parent=None, **attrs):
    span_id = uuid.uuid4().hex[:16]
    trace_id = parent["trace_id"] if parent else request_id
    span = {"trace_id": trace_id, "span_id": span_id, "parent_span_id": parent["span_id"] if parent else None}
    started = time.monotonic()
    status = "ok"
    error_type = None
    try:
        yield span
    except Exception as err:
        status = "error"
        error_type = type(err).__name__
        raise
    finally:
        duration = time.monotonic() - started
        _log(
            logging.INFO,
            "span",
            requestId=request_id,
            entryPoint=entry_point,
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=span["parent_span_id"],
            name=name,
            duration_ms=round(duration * 1000, 1),
            status=status,
            errorType=error_type,
            **attrs,
        )


def _request_id(request):
    headers = getattr(request, "headers", None) or {}
    rid = headers.get("x-request-id") if hasattr(headers, "get") else None
    return rid or uuid.uuid4().hex


def _error_type(err):
    if isinstance(err, (KeyError, TypeError, ValueError)):
        return "validation"
    code = getattr(err, "code", None) or getattr(err, "status", None)
    if code is not None:
        return "payment_error:%s" % code
    return "internal"


def checkout(request):
    request_id = _request_id(request)
    entry_point = getattr(request, "entry_point", "http_checkout")
    started = time.monotonic()
    outcome = "error"
    stage = "validate"

    with _span("checkout", request_id, entry_point) as checkout_span:
        try:
            cart = request.json["cart"]
            total = sum(item["price"] * item["qty"] for item in cart)
            _log(logging.INFO, "checkout_started", requestId=request_id, entryPoint=entry_point,
                 itemCount=len(cart), totalCents=total)

            stage = "charge"
            charge_started = time.monotonic()
            try:
                with _span("payment_charge", request_id, entry_point, parent=checkout_span,
                           provider=getattr(payment_client, "name", type(payment_client).__name__)) as charge_span:
                    charge = payment_client.charge(request.user_id, total)
                    charge_span["charge_id"] = getattr(charge, "id", None)
            except Exception as err:
                payment_err = _error_type(err)
                METRICS["payment_charge_requests_total"].add({"outcome": payment_err})
                METRICS["payment_charge_duration_seconds"].observe(
                    {"outcome": payment_err}, time.monotonic() - charge_started)
                _log(logging.WARN, "payment_charge_failed", requestId=request_id, entryPoint=entry_point,
                     errorType=payment_err, durationMs=round((time.monotonic() - charge_started) * 1000, 1))
                raise
            METRICS["payment_charge_requests_total"].add({"outcome": "ok"})
            METRICS["payment_charge_duration_seconds"].observe(
                {"outcome": "ok"}, time.monotonic() - charge_started)

            outcome = "success"
            _log(logging.INFO, "checkout_succeeded", requestId=request_id, entryPoint=entry_point,
                 chargeId=charge.id, totalCents=total)
            return {"charge_id": charge.id, "total": total}
        except Exception as err:
            _log(logging.ERROR, "checkout_failed", requestId=request_id, entryPoint=entry_point,
                 stage=stage, errorType=_error_type(err), errorMessage=str(err)[:200])
            raise
        finally:
            duration = time.monotonic() - started
            METRICS["checkout_requests_total"].add({"outcome": outcome})
            METRICS["checkout_duration_seconds"].observe({"outcome": outcome}, duration)
