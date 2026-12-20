# feature/async-billing vs main

Range: `main...feature/async-billing` (`cf6bd73` → `9cbe123`, 2 files, +6 −1).

## What changed

- **`src/api.py` (modified)**
  - Adds `import queue`.
  - `handle(request)` no longer calls `billing.charge(request.order)`. It now calls `queue.publish("charge", request.order)` and returns `{"status": "accepted"}`.
- **`src/worker.py` (new)**
  - `consume(message)` calls `gateway.charge(message.order.total)`.
- **`src/billing.py` (untouched)**
  - Still defines `charge(order)` → `gateway.charge(order.total)`, but `handle()` no longer calls it.

## Where it propagates

- **Request path:** `api.handle` becomes fire-and-forget for charging. Its return value changes from the synchronous charge result to the fixed `{"status": "accepted"}` acknowledgement; callers no longer observe the charge outcome.
- **Queue:** a new `"charge"` topic is introduced at `queue.publish("charge", request.order)`. `worker.consume(message)` is the consumer and reads `message.order.total`.
- **Gateway:** the `gateway.charge` call moves from `billing.charge` (reached synchronously from `handle`) to `worker.consume`, which calls the gateway directly and duplicates `billing.charge`'s gateway call. `billing.charge` stays in the tree with no caller in this repository.
- **Not in this diff:** no worker registration/startup, queue configuration, retry, failure handling or idempotency is added; those transitions are unaddressed here.

## Artifacts

- `walkthrough.html` — self-contained four-stage walkthrough (sync path → queued topology → call sequence → code detail).
- `pr-pack/pr-pack.json` and `pr-pack/src/` — change-marked view sources and story manifest.
- `pr-pack/out/` — built pack: `views/after.html`, `views/flow.html`, `views/before.html`, `views/focus.html`, `views/walkthrough.svg` and `pr-pack.md`.
