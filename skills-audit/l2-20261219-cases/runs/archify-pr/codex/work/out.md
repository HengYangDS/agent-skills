# Async billing: what the caller gets back

[Open the walkthrough](walkthrough.html) · `main` (`d27ef18`) → `feature/async-billing` (`dd34043`) · 2 files changed, +6/−1.

- **Before:** `handle` returned `billing.charge(request.order)` (`src/api.py:2`). The unchanged helper returned `gateway.charge(order.total)` (`src/billing.py:1–2`), so the caller waited for the gateway result.
- **Now:** `handle` calls `queue.publish("charge", request.order)`. If that call returns normally, the caller gets `{"status": "accepted"}`, not a payment result (`src/api.py:3–5`).
- **Worker:** The new `consume(message)` bypasses the helper and returns `gateway.charge(message.order.total)` to its own invoker (`src/worker.py:1–2`). No result flows back to `handle`.

**Runtime limit:** In isolated Python, `import queue` resolves to the standard library, which has no `publish`; the handler raises `AttributeError` before returning. The repository supplies no subscription, order-to-message wrapper or gateway binding. The queue-to-worker link is intended, not demonstrated.
