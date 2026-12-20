# ADR-0001: Webhooks for Payment Status Updates

**Status**: Accepted
**Date**: 2026-12-19

## Context

Payment status is currently discovered by polling the payment provider. Polling
sets the freshness of status changes to the poll interval, spends requests on
unchanged payments, and scales with the number of in-flight payments. Status
changes that need prompt handling—failures, disputes, refunds—wait for the next
poll like every other change. The team has decided to receive status updates
pushed by the provider instead.

## Decision

Payment status updates are delivered by webhooks from the payment provider to
an HTTP endpoint we expose. The endpoint verifies the provider's signature,
deduplicates deliveries by event id, and applies each event idempotently. The
event payload is treated as a notification: the authoritative payment state is
still read from the provider's API when an event is handled, so out-of-order or
replayed deliveries cannot leave our records inconsistent with the provider.

Polling is kept only as a reconciliation fallback for events that were missed
or failed permanently; it is no longer the path that carries normal status
updates.

## Consequences

### Positive

- Status changes reach us within seconds of occurring instead of within one
  poll interval.
- Request volume no longer grows with the number of in-flight payments.
- Retries and failure handling for delivery move to the provider.

### Negative

- We now operate a public HTTPS endpoint: signature verification, replay
  protection, and request size limits are our responsibility.
- Handling is eventually consistent. Duplicate, late, and out-of-order
  deliveries are normal, so every handler must be idempotent.
- Local development and tests need a way to send or replay signed events.

### Risks

- Missed or unreachable deliveries: mitigated by the reconciliation poll and by
  alerting when no events arrive while payments are pending.
- Endpoint outage during delivery: mitigated by the provider's retry schedule
  plus reconciliation.
- Secret rotation for signature verification: mitigated by accepting the old
  and new secrets during a rotation window.

## Implementation Notes

- Store processed event ids so duplicate deliveries are acknowledged without
  being applied twice.
- Acknowledge quickly and process asynchronously; a slow response is treated by
  the provider as a failed delivery.
- Keep the poll interval configurable, since the right value depends on the
  provider's retry window.
