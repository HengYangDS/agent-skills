# Code Map — Checkout Flow

Updated: 2026-12-19

## Entry point

There is **no HTTP route registration** anywhere in this repository. The only entry is the handler function `post_checkout(request)` in `app/routes.py:3`. The name suggests `POST /checkout`, but that binding is **inferred**, not confirmed.

## Flow (confirmed from code)

```
POST /checkout (inferred, unregistered)
  -> app/routes.py:post_checkout(request)          layer 4
       reads request.json['cart_id'], request.json['user_id']
  -> app/services.py:checkout(cart_id, user_id)    layer 4
       get_cart(cart_id) -> {'items': [cart_id], 'total': 100}
       builds order = {'user_id', 'items', 'total'}
       save_order(order)
  -> app/db.py:save_order(order)                   layer 5
       ORDERS[1] = order
       returns {'id': 1, **order}
  <- returns unchanged up the call chain to post_checkout's caller
```

## Dependencies

- Python modules only: `app/services.py`, `app/db.py` (package-relative absolute imports `app.*`; no `__init__.py`, no third-party packages, no manifest).
- No UI, state layer, HTTP framework, router, queue, cache, external gateway, tests, or deployment config in the repository.
- Storage is the module-level dict `ORDERS = {}` at `app/db.py:1`; it is process-local and not persisted.

## Uncertainties

- `unknown` — HTTP method/path binding for `post_checkout`; no framework or registration exists in the repo.
- `unknown` — `request.json` type, schema and validation; handler assumes a dict-like object with `cart_id` and `user_id` (KeyError if missing).
- `unknown` — whether `ORDERS` is a stub for a real database or the intended store; nothing in the repo connects it to a persistent store.
- `unknown` — order id semantics: `save_order` hardcodes `id: 1` and writes to `ORDERS[1]`, so every checkout overwrites the single entry; no generation or collision handling is visible.
- `unknown` — callers of `post_checkout`; none exist in the repository.
- `inferred` — the route is `POST /checkout`, inferred only from the function name.

## Cache files

- `.code-map/graph.json` — 5 nodes, 5 edges, statuses and file hashes.
- `.code-map/INDEX.md` — compact human/agent index.
- `.code-map/handshake.json` — structured handoff contract (mode EXPLORE).
