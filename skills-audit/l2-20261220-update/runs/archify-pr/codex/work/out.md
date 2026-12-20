# Async billing: accepted is not a charge result

[Open the walkthrough](walkthrough.html) · `main` (`75af1f1`) → `feature/async-billing` (`9b26aaf`) · 2 files changed, +6/−1.

- **Before:** `handle` returned `billing.charge(request.order)` (`src/api.py:2`). The helper returned `gateway.charge(order.total)` (`src/billing.py:1–2`), so the caller got the gateway result.
- **Now:** `handle` calls `queue.publish("charge", request.order)`. If that call returns normally, the caller gets `{"status": "accepted"}` without waiting for a charge (`src/api.py:3–5`).
- **Worker:** The new `consume(message)` returns `gateway.charge(message.order.total)` directly (`src/worker.py:1–2`). It bypasses the unchanged billing helper. Its result does not flow back to the API caller.

**Integration gap:** The API passes an order, but the worker expects `message.order`. The branch shows neither a queue implementation nor a subscription or adapter connecting the two. Delivery and successful charging are unverified.
