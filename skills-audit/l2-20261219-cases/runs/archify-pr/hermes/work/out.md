# Async billing — feature/async-billing vs main

Diff: 2 files, +6 / -1 (merge-base 1ad2347 → head e42290f).

## What changed

- `src/api.py`: `handle(request)` no longer returns `billing.charge(request.order)`. It now imports `queue`, calls `queue.publish("charge", request.order)`, and returns `{"status": "accepted"}` immediately.
- `src/worker.py` (new): `consume(message)` calls `gateway.charge(message.order.total)`.

## Where it propagates

- **Caller of `handle`** gets an acceptance acknowledgement instead of the charge result; the charge now happens after the response.
- **`queue`** becomes a new runtime dependency of the API path (new `import queue`, new `"charge"` topic/message carrying the whole order).
- **`worker.consume`** is the new consumer of `"charge"` messages; it reads `message.order.total` and calls `gateway.charge` directly.
- **`billing.charge(order)`** (`src/billing.py`) is unchanged and still defined, but `handle` was its only caller, so it is no longer reached from the request path; the worker bypasses it.
- **`gateway.charge(total)`** keeps its contract; its caller moves from `billing.charge` to `worker.consume`.
