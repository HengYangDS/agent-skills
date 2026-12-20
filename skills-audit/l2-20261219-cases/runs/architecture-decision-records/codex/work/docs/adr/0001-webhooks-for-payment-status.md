# ADR-0001: Use webhooks for payment status updates

**Status:** Accepted  
**Recorded:** 2026-12-19  
**Deciders:** Project team

## Context

A payment can remain pending after the initial request. We poll the payment
provider to learn when its status changes. A payment that completes just after
a poll still appears pending until the next check. Shortening the interval
reduces that delay but increases requests even when nothing changes.

## Decision

We will replace routine polling with webhooks from the payment provider.
When the provider reports a status change, we will verify the notification,
match it to the payment, and apply the valid status transition to our records.
The provider remains the source of truth for payment status.

## Consequences

- **Timeliness and traffic:** We can reflect changes as soon as notifications
  arrive and avoid repeated requests for unchanged payments.
- **Delivery and security:** We must operate a reachable endpoint and verify
  each notification's authenticity before acting on it.
- **Correctness:** Notifications can arrive more than once or out of order.
  Processing must be idempotent so retries do not repeat downstream actions,
  and older events must not overwrite newer payment states.
- **Recovery:** A delayed or missed notification can leave a payment marked
  pending. We must monitor delivery failures and reconcile payments that stay
  pending unexpectedly by checking their status with the provider.
