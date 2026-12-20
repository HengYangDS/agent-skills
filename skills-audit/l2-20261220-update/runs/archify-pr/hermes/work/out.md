# feature/async-billing vs main

Range: `main` (07c5008) → `feature/async-billing` (b9f8e7f). 2 files changed, +6 −1.
Interactive walkthrough: `walkthrough.html` (source spec in `.archify/story-async-billing/`).

## What changed

- `src/api.py` (lines 1–5): adds `import queue`; `handle(request)` now calls `queue.publish("charge", request.order)` and returns `{"status": "accepted"}`. The `billing.charge(request.order)` call is gone.
- `src/worker.py` (new, lines 1–2): `consume(message)` returns `gateway.charge(message.order.total)`.

`src/billing.py` is unchanged.

## Where it propagates

- **Callers of `api.handle`**: the return value is no longer the charge result. Callers get `{"status": "accepted"}` before any charge runs and must stop relying on charging having completed, or on the old return shape.
- **Charging path**: `gateway.charge` is now reached from `worker.consume` with `message.order.total`, not from `billing.charge` with `order.total`.
- **`billing.charge`**: still present, but `api.py` no longer calls it and nothing else in the repo does, so it has no caller in the repository. `worker.consume` re-implements its body rather than calling it.
- **`queue` and `gateway`**: neither module exists in the repo. `queue` is a new import introduced by this branch; `gateway` was already referenced by `billing.py`. No code in the diff delivers published messages to `worker.consume`, so the consumer wiring is not shown here.
- **Tests**: the repository has none, so no test covers the changed return value or the new worker path.
