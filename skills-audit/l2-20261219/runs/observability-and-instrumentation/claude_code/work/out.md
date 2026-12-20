# Checkout signals

Questions these signals answer for on-call:

1. Are checkouts slow, and how slow (p95/p99)?
2. Is the time spent in the payment provider or in our own code?
3. When checkout fails, is it a bad request or a payment failure, and which error?

## Structured log: `checkout_finished`

One JSON line per request, logged by the `checkout` logger when the handler finishes, on success and on failure.

| Field | Meaning |
| --- | --- |
| `event` | Always `checkout_finished` |
| `level` | `INFO` for `ok`, `WARNING` for `invalid_request`, `ERROR` for `payment_error` |
| `outcome` | `ok`, `invalid_request` (bad or missing cart) or `payment_error` (`payment_client.charge` raised) |
| `duration_ms` | Whole handler time |
| `payment_ms` | Time inside `payment_client.charge`; absent when the request failed before the charge |
| `request_id` | Taken from the `X-Request-Id` header, or generated when the header is missing |
| `trace_id` | Links the line to its trace |
| `user_id`, `item_count`, `total`, `charge_id` | Identifiers and counts only |
| `error_type` | Exception class name on failure |

Cart contents, prices per item and exception messages are not logged. The JSON is the log message, so the handler attached to this logger should use a plain `%(message)s` formatter.

To find slow requests, filter on `duration_ms > 2000`. If `payment_ms` is close to `duration_ms`, the time went to the provider.

## Metrics (Prometheus)

| Metric | Labels | Use |
| --- | --- | --- |
| `checkout_duration_seconds` (histogram) | `outcome` | Rate from `_count`, error rate by `outcome`, p95/p99 from buckets |
| `payment_charge_duration_seconds` (histogram) | `outcome` = `ok` or `error` | The same for the payment dependency |

Buckets: 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5 and 10 seconds. The labels come from fixed sets; user and request IDs stay in logs and traces.

Example p99 query: `histogram_quantile(0.99, sum by (le) (rate(checkout_duration_seconds_bucket[5m])))`.

## Trace spans (OpenTelemetry)

- `checkout`: the whole handler, with the attributes `checkout.request_id`, `checkout.item_count` and `checkout.outcome`.
- `payment.charge`: a child span around `payment_client.charge`.

A raised exception is recorded on the span and the span is marked as an error by OpenTelemetry's default behaviour.

## What the service must provide

- The `prometheus_client` and `opentelemetry-api` packages, a `/metrics` endpoint for the default registry, and an OpenTelemetry SDK with an exporter set up at startup. Without the SDK, spans do nothing and `trace_id` is all zeros.
- Not done here, because the framework and the payment client's interface are not visible in this file: returning `X-Request-Id` on the response, and passing the request ID to the payment provider.
