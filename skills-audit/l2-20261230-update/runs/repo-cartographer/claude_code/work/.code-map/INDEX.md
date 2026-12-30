# Code Map Index — checkout flow

Source: 3 Python files under `app/` (18 lines total). Cache built manually because the bundled
`cartographer.js` scanner only indexes `.ts/.tsx/.js/.jsx/.json`.

## Entry point

- `app/routes.py` — `post_checkout(request)` (API, layer 3). Reads `request.json['cart_id']` and
  `request.json['user_id']`, calls `services.checkout`. No HTTP framework/path declared.

## Flow (who calls whom)

```
post_checkout (app/routes.py)
  -> checkout(cart_id, user_id) (app/services.py)
       -> get_cart(cart_id) (app/db.py)            # stub: {'items': [cart_id], 'total': 100}
       -> save_order(order) (app/db.py)            # ORDERS[1] = order
  <- returns {'id': 1, 'user_id', 'items', 'total'}
```

## Layers

| Layer | Files / symbols | Status |
| --- | --- | --- |
| UI | none | n/a |
| State | none | n/a |
| API | `app/routes.py:post_checkout` | confirmed symbol; route binding unknown |
| Backend | `app/services.py:checkout` | confirmed |
| Database | `app/db.py:get_cart`, `app/db.py:save_order`, dict `ORDERS` | confirmed code; stub/in-memory |
| Infrastructure | none | n/a |

## Nodes (hash-validated)

| id | path | type | sha256 | mtime |
| --- | --- | --- | --- | --- |
| api:post_checkout | app/routes.py | api | c4a01378…9a4f31 | 1798597176 |
| backend:services.checkout | app/services.py | backend | 21160b84…eb5d6f | 1798597176 |
| database:get_cart, database:save_order | app/db.py | database | fe927477…919fe9 | 1798597176 |

Full hashes, edges and reasons: `graph.json`. Handshake contract: `handshake.json`.

## Unknowns (see handshake.json for reasons)

1. HTTP router -> `post_checkout`: no path, method or framework in repo.
2. `get_cart`: stub, real cart store absent.
3. `save_order`: in-memory dict, hard-coded id 1, no persistence.
4. Response status/serialization not defined.
5. Payload schema only inferred from dict-key access; no validation, no auth on `user_id`.
