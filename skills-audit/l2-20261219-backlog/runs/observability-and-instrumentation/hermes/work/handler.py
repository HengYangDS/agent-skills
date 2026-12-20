"""Checkout handler with structured logs, metrics and a trace span.

Standard library only. The shapes (JSON log lines, Prometheus metric names,
W3C trace context) follow the common conventions so they can move to the
OpenTelemetry / prometheus_client SDKs without touching checkout().
"""

import json
import logging
import re
import secrets
import time
from collections import defaultdict

logger = logging.getLogger("checkout")

# --- metrics -------------------------------------------------------------

# Prometheus default HTTP latency buckets cover a slow checkout without a custom tail.
_DURATION_BUCKETS = (0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)


class _Metrics:
    def __init__(self):
        self.requests = defaultdict(int)  # status label -> count
        self.duration_count = 0
        self.duration_sum = 0.0
        self.duration_buckets = [0] * len(_DURATION_BUCKETS)

    def observe(self, status, seconds):
        self.requests[status] += 1
        self.duration_count += 1
        self.duration_sum += seconds
        for i, bound in enumerate(_DURATION_BUCKETS):
            if seconds <= bound:
                self.duration_buckets[i] += 1


metrics = _Metrics()


def render_metrics():
    """Prometheus text exposition for the checkout metrics."""
    lines = [
        "# HELP checkout_requests_total Checkout requests by outcome.",
        "# TYPE checkout_requests_total counter",
    ]
    for status in sorted(metrics.requests):
        lines.append('checkout_requests_total{status="%s"} %d' % (status, metrics.requests[status]))
    lines += [
        "# HELP checkout_duration_seconds Wall time of checkout, including the payment charge.",
        "# TYPE checkout_duration_seconds histogram",
    ]
    for bound, count in zip(_DURATION_BUCKETS, metrics.duration_buckets):
        lines.append('checkout_duration_seconds_bucket{le="%s"} %d' % (bound, count))
    lines.append('checkout_duration_seconds_bucket{le="+Inf"} %d' % metrics.duration_count)
    lines.append("checkout_duration_seconds_sum %f" % metrics.duration_sum)
    lines.append("checkout_duration_seconds_count %d" % metrics.duration_count)
    return "\n".join(lines) + "\n"


# --- trace context -------------------------------------------------------

_TRACEPARENT = re.compile(r"^00-([0-9a-f]{32})-([0-9a-f]{16})-[0-9a-f]{2}$")


def _header(request, name):
    headers = getattr(request, "headers", None) or {}
    return headers.get(name) if hasattr(headers, "get") else None


def _parse_traceparent(value):
    """Return (trace_id, parent_span_id); start a new trace when absent or malformed."""
    match = _TRACEPARENT.match(value or "")
    if match and match.group(1) != "0" * 32 and match.group(2) != "0" * 16:
        return match.group(1), match.group(2)
    return secrets.token_hex(16), None


def _emit(event, **fields):
    logger.info(json.dumps({"event": event, **fields}, default=str))


# --- handler -------------------------------------------------------------


def checkout(request):
    started = time.perf_counter()
    trace_id, parent_span_id = _parse_traceparent(_header(request, "traceparent"))
    span_id = secrets.token_hex(8)
    fields = {
        "trace_id": trace_id,
        "span_id": span_id,
        "parent_span_id": parent_span_id,
        "request_id": getattr(request, "request_id", None) or _header(request, "x-request-id"),
        "user_id": getattr(request, "user_id", None),
    }
    status = "error"
    total = 0.0
    charge_id = None
    item_count = None
    try:
        cart = request.json["cart"]
        item_count = len(cart)
        total = sum(item["price"] * item["qty"] for item in cart)
        _emit("checkout.start", item_count=item_count, total=total, **fields)
        charge = payment_client.charge(request.user_id, total)
        charge_id = charge.id
        status = "ok"
        return {"charge_id": charge_id, "total": total}
    except Exception as exc:
        _emit("checkout.error", error_type=type(exc).__name__, error=str(exc)[:300], total=total, **fields)
        raise
    finally:
        elapsed = time.perf_counter() - started
        metrics.observe(status, elapsed)
        _emit(
            "checkout.end",
            status=status,
            duration_ms=round(elapsed * 1000, 3),
            total=total,
            charge_id=charge_id,
            **fields,
        )
        _emit(
            "span",
            name="checkout",
            status=status,
            duration_ms=round(elapsed * 1000, 3),
            item_count=item_count,
            total=total,
            charge_id=charge_id,
            **fields,
        )
