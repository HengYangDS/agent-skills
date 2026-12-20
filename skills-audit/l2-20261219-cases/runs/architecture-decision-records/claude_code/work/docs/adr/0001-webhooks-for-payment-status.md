# ADR-0001: Webhooks for payment status updates

**Status:** Accepted

## Context

The system learns about payment status changes by polling the payment provider's API. A scheduled job queries every pending payment at a fixed interval and records any status change it sees.

Polling sets a floor on how quickly a status change becomes visible, and that floor is the poll interval. Each round also sends one request per pending payment, including payments whose status did not change. Request volume therefore grows with the number of pending payments and competes for the provider's rate limit.

The payment provider offers webhooks. When a payment changes status, the provider sends an HTTP POST to a registered callback URL. Push delivery removes the poll interval and the per-payment request volume. It also adds obligations on our side: the endpoint has to stay reachable and every request has to be authenticated. The provider retries failed deliveries and can deliver an event more than once or out of order.

## Decision

The system uses provider webhooks as the primary source of payment status updates. Polling is no longer the primary path.

- The system exposes one HTTPS endpoint per environment to receive provider events. The endpoint verifies the provider's request signature before it processes an event and rejects requests that fail verification.
- The system treats every delivery as at least once and possibly out of order. Each handler is idempotent per provider event ID, and a status update applies only when it moves the payment forward along the allowed status transitions.
- The endpoint stores the event before it returns a 2xx response. Processing runs asynchronously from that stored record.
- A low-frequency reconciliation job still polls pending payments. It repairs status updates that no webhook delivered and reports each repair.

## Considered options

1. Keep polling: it needs no public endpoint and no signature verification, but latency and request volume stay tied to the poll interval and the number of pending payments.
2. Webhooks only, with polling removed: this gives the lowest latency and request volume, but one missed delivery leaves the payment in a stale status until someone notices it by hand.
3. Webhooks with a reconciliation poll as a backstop: this option was chosen. It keeps the latency and request benefits of push delivery and bounds the effect of a missed event to the reconciliation interval.

## Consequences

### Positive

- A status change becomes visible shortly after the provider records it, independent of an interval.
- Request volume on the provider API no longer grows with the number of pending payments.
- Each status change carries a provider event as its traceable cause.

### Negative

- The webhook endpoint is a public surface. It verifies signatures, stays available for provider retries, and needs its own monitoring.
- Handlers have to tolerate duplicate and out-of-order deliveries, which adds an ordering rule to the payment state machine.
- Local and test environments need a way to receive or replay provider events, because the provider can reach only a public URL.
- Delivery failures no longer appear as a poll result. The team monitors delivery failures and reconciliation repairs, and alerts on reconciliation mismatches.

### Risks

- A missed event leaves a payment in a stale status until the next reconciliation run. The reconciliation job bounds how long the payment stays stale, and an alert makes the gap visible.
- A forged or replayed request could change a payment status. Signature verification blocks forged requests, and idempotency per event ID blocks replays.
