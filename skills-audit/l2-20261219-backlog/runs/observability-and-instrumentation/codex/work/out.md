# Checkout diagnostics

- **How often does checkout fail?** Use the rate of the `checkout.calls` counter for `operation=checkout`. Divide its `outcome=error` rate by the rate across both outcomes (`success`, `error`). Filter to `operation=payment.charge` for the payment client. These are the only two metric dimensions.
- **Is payment driving tail latency?** Compare p95 and p99 of the `checkout.duration` histogram (milliseconds) by operation. For a slow request, compare the `checkout` span with its `payment.charge` child in the same trace. The parent includes the child; don't subtract aggregate percentiles.
- **Which call failed?** Join the JSON events `checkout.finished` and `payment.charge.finished` by `request_id`. Each reports `outcome`, `duration_ms` and, when available, `trace_id`. Success logs at INFO; failures log at ERROR with `error_type` and mark the span as failed. The handler omits cart contents, user and charge data, and exception messages from telemetry.

The service supplies `payment_client`. Enable INFO logging with a message-only formatter. For metrics and traces, install `opentelemetry-api` and configure SDK providers and exporters at startup; otherwise only logs are available. Instrument the HTTP server and payment transport to propagate trace context across services.
