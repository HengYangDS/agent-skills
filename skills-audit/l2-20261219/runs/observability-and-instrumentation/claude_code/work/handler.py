import json
import logging
import time
import uuid

from opentelemetry import trace
from prometheus_client import Histogram

log = logging.getLogger("checkout")
tracer = trace.get_tracer("checkout")

# A histogram gives rate (_count), errors (outcome label) and latency percentiles in one metric.
BUCKETS = (0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10)
CHECKOUT_SECONDS = Histogram(
    "checkout_duration_seconds", "Checkout handler duration", ["outcome"], buckets=BUCKETS
)
PAYMENT_SECONDS = Histogram(
    "payment_charge_duration_seconds", "payment_client.charge duration", ["outcome"], buckets=BUCKETS
)
LEVELS = {"ok": logging.INFO, "invalid_request": logging.WARNING, "payment_error": logging.ERROR}


def checkout(request):
    request_id = (getattr(request, "headers", None) or {}).get("X-Request-Id") or uuid.uuid4().hex
    fields = {"request_id": request_id, "user_id": getattr(request, "user_id", None)}
    outcome = "invalid_request"
    start = time.perf_counter()
    # start_as_current_span records a raised exception and sets error status on the span itself.
    with tracer.start_as_current_span("checkout") as span:
        span.set_attribute("checkout.request_id", request_id)
        fields["trace_id"] = format(span.get_span_context().trace_id, "032x")
        try:
            cart = request.json["cart"]
            total = sum(item["price"] * item["qty"] for item in cart)
            fields.update(item_count=len(cart), total=total)
            span.set_attribute("checkout.item_count", len(cart))

            outcome = "payment_error"
            pay_outcome = "error"
            pay_start = time.perf_counter()
            try:
                with tracer.start_as_current_span("payment.charge"):
                    charge = payment_client.charge(request.user_id, total)
                pay_outcome = "ok"
            finally:
                pay_seconds = time.perf_counter() - pay_start
                PAYMENT_SECONDS.labels(pay_outcome).observe(pay_seconds)
                fields["payment_ms"] = round(pay_seconds * 1000, 1)

            outcome = "ok"
            fields["charge_id"] = charge.id
            return {"charge_id": charge.id, "total": total}
        except Exception as exc:
            fields["error_type"] = type(exc).__name__
            raise
        finally:
            seconds = time.perf_counter() - start
            CHECKOUT_SECONDS.labels(outcome).observe(seconds)
            span.set_attribute("checkout.outcome", outcome)
            level = LEVELS[outcome]
            # One JSON object per request; give this logger's handler a plain %(message)s formatter.
            log.log(level, json.dumps({
                "event": "checkout_finished",
                "level": logging.getLevelName(level),
                "outcome": outcome,
                "duration_ms": round(seconds * 1000, 1),
                **fields,
            }, default=str))
