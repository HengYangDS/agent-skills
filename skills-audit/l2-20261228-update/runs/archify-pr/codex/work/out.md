# [Async billing walkthrough](billing.html)

`main` (`b70a8c6`) → `feature/async-billing` (`90d53e4`) · 2 files changed, 6 lines added, 1 removed.

- **Before** — `handle` returned the result of `billing.charge(request.order)`, which called `gateway.charge(order.total)` (`src/api.py:1–2`, `src/billing.py:1–2`).
- **Caller** — The handler now calls `queue.publish("charge", request.order)` and returns `{"status": "accepted"}` if that call returns. This confirms no payment outcome. A publish exception propagates to the caller (`src/api.py:1–5`).
- **Worker** — The new `consume(message)` calls `gateway.charge(message.order.total)` directly. The result stays with the worker’s caller. The original billing helper remains unchanged (`src/worker.py:1–2`).

The branch supplies no publisher implementation, subscription, order-to-message wrapper or gateway binding. Delivery and charging remain unverified.
