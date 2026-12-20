# Checkout instrumentation

Questions this answers for slow or failing checkouts in production:

1. Which checkout requests are slow, and is the time in validation or in the payment call?
2. What share of checkouts fail, and at which stage with which error type?
3. Is the payment provider slower or failing more than usual?

## Structured logs

One JSON object per line on the `checkout` logger. Every line has `event`, `requestId` (taken from `x-request-id`, otherwise generated) and `entryPoint` (`request.entry_point`, default `http_checkout`), so lines from one request and one caller can be pulled apart.

| event | level | fields |
| --- | --- | --- |
| `checkout_started` | info | `itemCount`, `totalCents` |
| `checkout_succeeded` | info | `chargeId`, `totalCents` |
| `checkout_failed` | error | `stage` (`validate` or `charge`), `errorType`, `errorMessage` (first 200 chars) |
| `payment_charge_failed` | warn | `errorType`, `durationMs` (the payment call failed and the error is re-raised) |
| `span` | info | trace span, see below |

No `user_id`, no request body, no card data. `errorType` is `validation`, `payment_error:<code>` (from the error's `code` or `status`), or `internal`; the provider name comes from `payment_client.name` if set.

## Metrics (RED)

In-process counters and histograms with bounded labels only:

- `checkout_requests_total{outcome="success"|"error"}` and `checkout_duration_seconds{outcome}` (histogram, buckets 0.05 to 10 s) on every checkout.
- `payment_charge_requests_total{outcome="ok"|<errorType>}` and `payment_charge_duration_seconds{outcome}` around the external payment call.

Read p95/p99 from the duration histograms. `metrics_snapshot()` returns the current values for testing or a scrape adapter.

## Trace

Each checkout opens a `checkout` span and the payment call opens a child `payment_charge` span (attributes `provider`, `charge_id`). Spans are emitted as `event=span` log records carrying `trace_id` (the `requestId`), `span_id`, `parent_span_id`, `name`, `duration_ms`, `status` and `errorType`. A slow checkout shows directly whether the time sits in the parent span or the payment child span.

## Limits

Stdlib only: no OpenTelemetry or Prometheus client is installed here, so spans leave as log records and metrics live in the process (no scrape endpoint yet). Swap the `_log`/`METRICS` calls for the real exporters when a backend exists.
