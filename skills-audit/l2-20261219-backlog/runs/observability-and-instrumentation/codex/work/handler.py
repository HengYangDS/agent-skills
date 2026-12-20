import json
import logging
from contextlib import ExitStack, contextmanager, suppress
from time import perf_counter
from uuid import uuid4

try:
    from opentelemetry import metrics, trace
except ModuleNotFoundError:
    tracer = None
else:
    tracer = trace.get_tracer(__name__)
    meter = metrics.get_meter(__name__)
    calls = meter.create_counter("checkout.calls")
    duration = meter.create_histogram("checkout.duration", unit="ms")

logger = logging.getLogger(__name__)


@contextmanager
def _observe(operation, request_id, *, client=False):
    event = {"event": f"{operation}.finished", "request_id": request_id}
    scope = ExitStack()
    span = None
    if tracer is not None:
        with suppress(Exception):
            span = scope.enter_context(
                tracer.start_as_current_span(
                    operation,
                    kind=trace.SpanKind.CLIENT if client else trace.SpanKind.INTERNAL,
                    attributes={"request_id": request_id},
                    record_exception=False,
                    set_status_on_exception=False,
                )
            )
            context = span.get_span_context()
            if context.is_valid:
                event["trace_id"] = trace.format_trace_id(context.trace_id)

    started = perf_counter()
    try:
        yield
    except BaseException as error:
        event["error_type"] = type(error).__name__
        raise
    finally:
        elapsed_ms = (perf_counter() - started) * 1000
        failed = "error_type" in event
        outcome = "error" if failed else "success"
        if tracer is not None:
            labels = {"operation": operation, "outcome": outcome}
            with suppress(Exception):
                calls.add(1, labels)
                duration.record(elapsed_ms, labels)
            if span is not None and failed:
                with suppress(Exception):
                    span.set_status(trace.StatusCode.ERROR)
                    span.set_attribute("error.type", event["error_type"])
            with suppress(Exception):
                scope.close()
        with suppress(Exception):
            event.update(outcome=outcome, duration_ms=elapsed_ms)
            logger.log(logging.ERROR if failed else logging.INFO, json.dumps(event))


def checkout(request):
    request_id = uuid4().hex
    with _observe("checkout", request_id):
        cart = request.json["cart"]
        total = sum(item["price"] * item["qty"] for item in cart)
        with _observe("payment.charge", request_id, client=True):
            charge = payment_client.charge(request.user_id, total)
        return {"charge_id": charge.id, "total": total}
