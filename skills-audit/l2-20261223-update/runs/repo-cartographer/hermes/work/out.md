# Checkout Flow Handoff

Scope: the checkout flow in this repository, from the HTTP route down to the data store and back.
Method: read-only inspection of all three source files; no code changed.

## Entry point

`app/routes.py::post_checkout(request)` — reads `request.json['cart_id']` and `request.json['user_id']` and calls `app/services.py::checkout`.

Status: `confirmed` for the function itself; `unknown` for how it is exposed over HTTP. The repo has no decorator, router registration, framework import, app object, or entry module, so the HTTP method and URL path cannot be determined from the code.

## Flow

1. `app/routes.py::post_checkout` extracts `cart_id` and `user_id` from `request.json` (plain dict access, no validation).
2. `app/services.py::checkout(cart_id, user_id)` calls `app/db.py::get_cart(cart_id)`.
3. `get_cart` returns a hardcoded cart: `{'items': [cart_id], 'total': 100}`.
4. `checkout` builds `order = {'user_id', 'items': cart['items'], 'total': cart['total']}` and calls `save_order(order)`.
5. `save_order` writes `ORDERS[1] = order` and returns `{'id': 1, **order}`.
6. That return value is passed straight back to the caller of `post_checkout`; there is no response formatting or status code in the repo.

```mermaid
graph LR
  R["post_checkout(request)"] --> S["checkout(cart_id, user_id)"]
  S --> G["get_cart(cart_id)"]
  G --> C["hardcoded cart dict"]
  S --> V["save_order(order)"]
  V --> O[("ORDERS[1]")]
  V --> R2["{'id': 1, ...order}"]
```

## Dependencies

- `app/routes.py` imports `app.services.checkout`.
- `app/services.py` imports `app.db.get_cart` and `app.db.save_order`.
- `app/db.py` imports nothing; `ORDERS` is a module-level in-memory dict. No database, ORM, migration, queue, cache, or external client exists in the repo.

## Uncertainties

- `unknown` — HTTP binding: no framework or route registration is present, so method and path are not knowable from this repo.
- `unknown` — `ORDERS` is never read anywhere in the repo; persistence and any downstream consumer are outside what is visible.
- `unknown` — `get_cart` does not read `ORDERS` or any other store; it returns a fixed cart, so the "read" side of the flow is a stub.
- `inferred` — `request.json` is assumed to be a mapping with both keys present; a missing key raises `KeyError`, and there is no error handling anywhere in the chain.
- `inferred` — the hardcoded key `ORDERS[1]` means each checkout overwrites the previous order; whether that is intentional is not stated.
- No tests or callers exist in the repo to confirm the return value's expected shape beyond the code itself.
