# Checkout instrumentation

`handler.py` emits three signals from `checkout()` using only the standard library. Metric names, log shape and trace context follow OpenTelemetry / Prometheus conventions, so they can be swapped for those SDKs later without changing the handler.

## Structured logs (`logger = "checkout"`, one JSON object per line)

| `event` | When | Fields |
| --- | --- | --- |
| `checkout.start` | cart read and total computed, before charging | `trace_id`, `span_id`, `parent_span_id`, `request_id`, `user_id`, `item_count`, `total` |
| `checkout.error` | payment charge or input failed (then re-raised) | same context fields, `error_type`, `error` (first 300 chars), `total` |
| `checkout.end` | always, in `finally` | context fields, `status` (`ok`/`error`), `duration_ms`, `total`, `charge_id` |
| `span` | always, in `finally` | context fields, `name` (`checkout`), `status`, `duration_ms`, `item_count`, `total`, `charge_id` |

`request_id` comes from `request.request_id` or the `x-request-id` header. `total` is the order amount, not a duration; `duration_ms` is wall time around the whole handler, including `payment_client.charge`.

## Metrics (`render_metrics()` returns Prometheus text)

- `checkout_requests_total{status="ok"|"error"}` — counter, one increment per request.
- `checkout_duration_seconds` — histogram of handler wall time, buckets 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10, +Inf, with `_sum` and `_count`.

The metrics live in process memory (`handler.metrics`); expose `render_metrics()` on your scrape endpoint. They do not survive a restart and are per worker process.

## Trace span

Each request produces one span named `checkout`, emitted as a `span` log record (no collector is shipped). Trace context is read from the W3C `traceparent` header: a valid header keeps the incoming `trace_id` and sets `parent_span_id`; otherwise a new trace starts. Log lines carry `trace_id` and `span_id`, so a slow request can be found by filtering `checkout.end` on high `duration_ms` and pulling the related lines by `trace_id`.

## Debugging a slow checkout

1. Filter logs for `event="checkout.end"` and sort by `duration_ms`; the tail shows which requests are slow and whether they ended `ok` or `error`.
2. Take the `trace_id` of a slow request and list every log line with that ID to see the item count, total and charge result.
3. Check `checkout_duration_seconds_bucket{le="1.0"}` growing against `le="5.0"` to see whether slowness is spreading, and `checkout_requests_total{status="error"}` to see whether it correlates with failures.
