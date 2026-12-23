# Code Map Index

Repo: checkout flow (3 Python files, no framework). Generated 2026-12-23T02:19:29Z, mode EXPLORE.

## Entry point

- `app/routes.py::post_checkout(request)` — reads `request.json['cart_id']` and `request.json['user_id']`, returns `checkout(...)`.

## Call chain (confirmed unless marked)

```
post_checkout (app/routes.py)
  -> checkout(cart_id, user_id) (app/services.py)
       -> get_cart(cart_id) (app/db.py)   [stub: returns {'items': [cart_id], 'total': 100}]
       -> save_order(order) (app/db.py)   [ORDERS[1] = order; returns {'id': 1, **order}]
```

## Layers

| Layer | Files |
| --- | --- |
| UI | none |
| State | none |
| API (HTTP contract) | none declared (handler only) |
| Backend | `app/routes.py`, `app/services.py` |
| Database | `app/db.py` (`ORDERS` in-memory dict; no real database) |
| Infrastructure | none |

## Nodes (path, hash, size)

- `app/routes.py` c4a01378f1992f57 133B
- `app/services.py` 21160b8450f75f77 212B
- `app/db.py` fe927477cfa6db7b 158B

## Unknowns

- HTTP framework, route path, HTTP method: not in repo.
- Request/response schema: inferred from dict indexing.
- Cart source: stub only.
- Persistence: process-local dict, hardcoded key 1, no read-back path.
