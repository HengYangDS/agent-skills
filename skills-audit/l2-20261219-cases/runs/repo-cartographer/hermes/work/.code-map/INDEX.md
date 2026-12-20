# Index — Checkout Flow (.code-map/INDEX.md)

Updated: 2026-12-19T15:40:00.000Z
Entry point: `app/routes.py#post_checkout` (HTTP binding inferred: `POST /checkout`, not registered in repo)
Cache: `graph.json` (5 nodes, 5 edges, 0 cycles) · `handshake.json` (mode EXPLORE)

## Layer 3 — API / contract

- `POST /checkout` (inferred, virtual) — no route registration exists; inferred from handler name.

## Layer 4 — Backend

- `app/routes.py` — `post_checkout(request)`; reads `request.json['cart_id']`, `request.json['user_id']`.
- `app/services.py` — `checkout(cart_id, user_id)`; calls `get_cart`, builds order, calls `save_order`.

## Layer 5 — Database

- `app/db.py` — `get_cart(cart_id)` returns hardcoded `{'items': [cart_id], 'total': 100}`; `save_order(order)` writes `ORDERS[1]` and returns `{'id': 1, **order}`.
- `ORDERS` (`app/db.py:1`) — in-memory dict, process-local, single key 1.

## Layer 1, 2, 6

Empty — no UI, state, queue, cache, or external gateway code in the repository.

## Who calls whom

- `POST /checkout` (inferred) → `app/routes.py`
- `app/routes.py` → `app/services.py` (imports, calls `checkout`)
- `app/services.py` → `app/db.py` (imports, calls `get_cart`, `save_order`)
- `app/db.py` → `ORDERS` (reads/writes key 1)

## Unknowns

- HTTP method/path registration, request schema, caller, persistence target, order id generation — see `handshake.json`.
