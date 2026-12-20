# Feature branch summary: `feature/async-billing` vs `main`

Range: `main...feature/async-billing` (`a011884` → `55466aa`, three-dot merge-base) — 2 files changed, +6 / −1.

## What changed

- `src/api.py`: `handle(request)` no longer calls `billing.charge(request.order)` (base line 2). It imports `queue` (line 1), publishes `"charge"` with `request.order` (`queue.publish("charge", request.order)`, line 4), and immediately returns `{"status": "accepted"}` (line 5).
- `src/worker.py` (new): `consume(message)` returns `gateway.charge(message.order.total)` (lines 1–2).
- `src/billing.py` (unchanged): `charge(order)` still returns `gateway.charge(order.total)`, but the feature branch has no remaining caller of `billing.charge` under `src/`.

## Where it propagates

- **Request path:** `api.handle` now returns as soon as the `"charge"` message is published; the synchronous `billing.charge` call and its return value are removed from the request.
- **New queue hop:** the `"charge"` message carries `request.order` from `api.handle` to the queue, and the worker receives it in `consume(message)`.
- **Charge owner:** the worker now invokes `gateway.charge(message.order.total)` directly, instead of the gateway call arriving through `billing.charge`.
- **Billing module:** `src/billing.py` is unchanged and keeps its `gateway.charge` call, but the API no longer reaches it; no other file under `src/` calls `billing.charge` on the branch.

## Walkthrough artifacts

- `pr-pack/views/topology.html` — architecture view: API handler (modified) → charge queue (added) → worker (added) → gateway, with the removed API-to-billing call drawn in place and the unchanged billing-to-gateway edge kept.
- `pr-pack/views/flow.html` — sequence view: the synchronous before path marked removed, and the queued after path marked added, with message payloads.
- Supporting pack files: `pr-pack/pr-pack.json`, `pr-pack/pr-pack.md`, `pr-pack/views/*-light.svg`, `pr-pack/views/*-dark.svg`, `pr-pack/pr-pack.receipt.json`.

Checks: `pr validate`, `pr build`, and both views' `finalize` and built-HTML `browser-check` passed. This was automated verification only; no visual inspection was requested or done. No remote `origin` is configured, so the pack was not attached to a PR.
