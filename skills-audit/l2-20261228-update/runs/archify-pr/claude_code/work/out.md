# Feature branch vs main: async billing

Range: `main` (`041fe21`) → `feature/async-billing` (`aea9a28`), 2 files changed, 6 additions, 1 deletion.

## What changed

- **`src/api.py` — `handle(request)`** now imports `queue`, calls `queue.publish("charge", request.order)`, and returns `{"status": "accepted"}`. The old synchronous call `billing.charge(request.order)` is removed.
- **`src/worker.py` — new `consume(message)`** calls `gateway.charge(message.order.total)`.
- **`src/billing.py`** is unchanged: `charge(order)` still calls `gateway.charge(order.total)`, but `api.handle()` no longer calls it.

## Where it propagates

- **Request path:** charging moves out of `handle()` into a queue hop; `handle()` returns as soon as the job is published.
- **Response contract:** callers of `handle()` receive `{"status": "accepted"}` instead of the charge result.
- **Charge call:** `gateway.charge(...)` is now reached from `worker.consume()` with `message.order.total`, instead of from `billing.charge()` with `order.total`.
- **Queue:** a new `"charge"` channel connects `api.handle()` to `worker.consume()`.
- **Billing module:** `billing.charge()` remains in the tree but has no caller on the `handle()` path.
- **Payload sites:** `api.handle()` publishes `request.order`; `worker.consume()` reads `message.order.total` (as written in the two files).

## Walkthrough artifacts (local only, nothing published)

- `walkthrough.html` — self-contained interactive stage player for the walkthrough.
- `views/topology.html` — change-marked architecture view (sync hop removed, queue and worker added).
- `views/flow.html` — change-marked sequence view (before/after request flow).
- `views/walkthrough-light.svg` / `views/walkthrough-dark.svg` — animated story SVGs.
- `pr-pack.md` and `pr-pack.receipt.json` — pack Markdown and build receipt.
