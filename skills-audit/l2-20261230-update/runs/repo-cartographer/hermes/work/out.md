# Checkout flow handoff

## Entry point

- `app/routes.py:3` — `post_checkout(request)` (inferred HTTP route: `POST /checkout`; no framework decorator or router wiring exists in the repository).
- Mode: EXPLORE. No production code was changed.

## Flow (route -> service -> database and back)

```mermaid
graph LR
  Route["app/routes.py: post_checkout"] --> Service["app/services.py: checkout(cart_id, user_id)"]
  Service --> GetCart["app/db.py: get_cart(cart_id)"]
  Service --> SaveOrder["app/db.py: save_order(order)"]
  SaveOrder --> Orders[("ORDERS dict (in-memory)")]
  SaveOrder -. return {'id': 1, **order} .-> Route
```

1. `post_checkout(request)` reads `request.json['cart_id']` and `request.json['user_id']` and calls `checkout(cart_id, user_id)` (`app/routes.py:3-4`).
2. `checkout` loads the cart via `get_cart(cart_id)` and builds `order = {'user_id', 'items', 'total'}` from `cart['items']` and `cart['total']` (`app/services.py:3-5`).
3. `get_cart` returns a stub `{'items': [cart_id], 'total': 100}` (`app/db.py:3-4`).
4. `save_order` writes `ORDERS[1] = order` and returns `{'id': 1, **order}` (`app/db.py:6-8`), which propagates back through `checkout` as the return value.

## Dependencies

- `app/routes.py` -> `app.services.checkout`
- `app/services.py` -> `app.db.save_order`, `app.db.get_cart`
- No third-party imports, no persistence library, no external services.

## Explicit uncertainties

- `inferred`: HTTP method/path `POST /checkout` — derived from the function name only; the repository has no framework binding or route table.
- `inferred`: `request` exposes a parsed JSON dict as `request.json` — no request class or handler contract is present.
- `inferred`: "database" layer is the module-level `ORDERS = {}` dict in `app/db.py:1`; it is process-local and not persistent.
- `confirmed`: `save_order` always writes key `1` (`ORDERS[1] = order`), so every checkout overwrites the same record; this looks like a stub, not a real store.
- `confirmed`: `get_cart` ignores any cart storage and returns a hardcoded total of 100.
- `unknown`: persistence backend, real cart lookup, and error handling for missing `cart_id`/`user_id` or unknown cart — none exist in the code.
