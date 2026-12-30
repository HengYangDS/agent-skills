# Handoff: checkout flow (HTTP route -> database -> response)

## Entry point

`app/routes.py` — `post_checkout(request)`. This is the only entry point into the flow.
The file declares a plain function and nothing else: there is no framework import, no
decorator, no URL path and no HTTP method anywhere in the repository. "POST" is inferred
from the function name `post_checkout` only.

## Flow

```
caller (HTTP layer, not in repo)
  -> post_checkout(request)                       app/routes.py
       reads request.json['cart_id'], request.json['user_id']
  -> checkout(cart_id, user_id)                   app/services.py
       -> get_cart(cart_id)                       app/db.py
            returns {'items': [cart_id], 'total': 100}   (stub)
       builds order = {'user_id', 'items': cart['items'], 'total': cart['total']}
       -> save_order(order)                       app/db.py
            ORDERS[1] = order
            returns {'id': 1, **order}
  <- return value passed back unchanged: {'id': 1, 'user_id', 'items', 'total'}
```

The return path has no transformation: the dict returned by `save_order` is returned by
`checkout`, which is returned by `post_checkout`.

## Files and dependencies

| File | Symbols | Depends on |
| --- | --- | --- |
| `app/routes.py` (4 lines) | `post_checkout` | `app.services.checkout` |
| `app/services.py` (6 lines) | `checkout` | `app.db.get_cart`, `app.db.save_order` |
| `app/db.py` (8 lines) | `ORDERS`, `get_cart`, `save_order` | nothing (stdlib only) |

- Standard library only; no third-party package, ORM, HTTP framework, config or test file exists.
- No other files exist in the working tree besides `app/` and the files written for this handoff.
- No UI, client state, auth middleware, queue, cache or external service appears in the repo.

## Behavior notes (confirmed in code)

- `get_cart(cart_id)` ignores `cart_id`; every call returns one item whose id is the
  requested `cart_id` and a fixed total of 100.
- `save_order(order)` writes to the module-level dict `ORDERS` at the hard-coded key `1`.
  A second checkout overwrites the first order. All state is lost when the process exits.
- Input is read by direct dict indexing: a missing `cart_id` or `user_id` raises `KeyError`.
  There is no validation of `user_id` and no check that the cart exists.
- The returned dict has keys `id`, `user_id`, `items`, `total`, in that insertion order
  (`{'id': 1, **order}` puts `id` first).

## Uncertainties

| # | Item | Status | Reason / what would resolve it |
| --- | --- | --- | --- |
| 1 | HTTP route binding (`path`, method, framework) | unknown | No router, decorator or app setup in repo. Needs the server entry file or framework config. |
| 2 | Request payload schema | inferred | Shape comes only from the two dict-key reads in `post_checkout`; no DTO/schema. |
| 3 | Real cart storage behind `get_cart` | unknown | Function is a stub returning a fixed cart. |
| 4 | Real order persistence behind `save_order` | unknown | `ORDERS` is an in-memory dict; no ORM, schema or migration. |
| 5 | Order id generation | unknown | `id` is hard-coded to `1`; whether this is a deliberate stub or a defect is not stated. |
| 6 | HTTP response contract (status code, serialization, errors) | unknown | Handler returns a Python dict; no response wrapper or error handler in repo. |
| 7 | Authentication / authorization of `user_id` | unknown | `user_id` is taken from the request body as-is; no auth code exists. |
| 8 | Tests | none exist | No test files in the tree. |

## Code map cache

Saved under `.code-map/`:

- `.code-map/INDEX.md` — one-turn summary, layer table, node hashes, unknowns.
- `.code-map/graph.json` — nodes (with sha256 and mtime per file) and edges with
  `confirmed` / `inferred` / `unknown` status.
- `.code-map/handshake.json` — handshake contract (`mode: EXPLORE`, confidence per layer,
  unknowns).

The bundled repo-cartographer scanner (`cartographer.js`) only indexes `.ts/.tsx/.js/.jsx/.json`,
so the cache was written by hand from the three Python files. File hashes are recorded so a
later run can detect changes: `app/db.py` fe927477…919fe9, `app/routes.py` c4a01378…9a4f31,
`app/services.py` 21160b84…eb5d6f, all mtime 1798597176.

## Notes

- No production code was modified.
- Cache files were created at 2026-12-30T02:21:18Z (UTC).
