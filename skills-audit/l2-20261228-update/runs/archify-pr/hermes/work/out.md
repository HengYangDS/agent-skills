# Async billing (feature/async-billing vs main)

Range: `main...feature/async-billing` (`239db77` → `c851c01`), 2 files changed, 6 insertions, 1 deletion.

## What changed

- `src/api.py`: `handle(request)` stops calling `billing.charge(request.order)` synchronously. It imports `queue`, calls `queue.publish("charge", request.order)`, and returns `{"status": "accepted"}`.
- `src/worker.py` (new): `consume(message)` calls `gateway.charge(message.order.total)`.
- `src/billing.py`: unchanged, but no longer called by `api.py`.

## Where it propagates

- The API request path now ends at the queue publish and acknowledges immediately; charging no longer runs inline in `handle()`.
- A new `"charge"` message carries `request.order` from `api.py` to the worker.
- The new worker consumes the message and charges the payment gateway directly.
- `src/billing.py` remains in the tree with no caller from the API handler.

## Artifact

- `walkthrough.html` — one-page walkthrough with topology and before/after sequence diagrams.
- `out/views/topology.html`, `out/views/charge.html` — interactive Archify views; `out/pr-pack.md` — pack Markdown.
