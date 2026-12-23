# Checkout Flow Handoff

## Entry point

- `app/routes.py::post_checkout(request)` — the only function that can serve as an HTTP entry point.
- It is a plain function: the repository declares no web framework, router, decorator, route path, HTTP method, server entry, or package manifest. The route binding is **unknown**.
- It reads `request.json['cart_id']` and `request.json['user_id']` and returns the result of `checkout(...)` unchanged.

## Flow (request to storage and back)

1. **Route** — `app/routes.py:3` `post_checkout(request)` extracts `cart_id` and `user_id` from `request.json` and calls `checkout(cart_id, user_id)`.
2. **Service** — `app/services.py:3` `checkout(cart_id, user_id)`:
   - `cart = get_cart(cart_id)` (`app/db.py:3`) returns the literal `{'items': [cart_id], 'total': 100}`. It ignores any real cart data and reads no store.
   - builds `order = {'user_id': user_id, 'items': cart['items'], 'total': cart['total']}`.
   - returns `save_order(order)`.
3. **Store** — `app/db.py:6` `save_order(order)` writes `ORDERS[1] = order` into the module-level dict `ORDERS = {}` (`app/db.py:1`) and returns `{'id': 1, **order}`. There is no database, ORM, query, or migration; the "database" is a process-local dict, and key `1` is hardcoded.
4. **Back** — `save_order` returns the order dict to `checkout`, which returns it to `post_checkout`, which returns it to whoever called it. No serializer, HTTP status code, or error handling is visible.

```mermaid
graph LR
  Req[request.json: cart_id, user_id] --> R[app/routes.py::post_checkout]
  R --> S[app/services.py::checkout]
  S --> GC[app/db.py::get_cart]
  S --> SO[app/db.py::save_order]
  SO --> O[(app/db.py::ORDERS dict, key 1)]
  SO --> Resp[{'id': 1, ...order}]
  Resp --> S --> R
```

## Dependencies

| Layer | Resource | Status | Evidence |
| --- | --- | --- | --- |
| UI | none | confirmed absent | no UI files |
| State | none | confirmed absent | no state/hook files |
| API / HTTP contract | route path, method, request/response schema undeclared | unknown | `post_checkout` has no framework decorator or registration |
| Backend | `app/routes.py`, `app/services.py` | confirmed | direct imports: `from app.services import checkout`, `from app.db import save_order, get_cart` |
| Database | `app/db.py::ORDERS` in-memory dict; `get_cart` stub | confirmed | file contents |
| Infrastructure | none | confirmed absent | no cache, queue, gateway, worker, env, or config |

Runtime dependencies: Python standard library only; no `requirements.txt`, `pyproject.toml`, `__init__.py`, tests, or config files exist in the repository.

## Confidence

- Backend and database (in-memory) nodes/edges: **confirmed** from the three source files.
- Request/response shape: **inferred** from dict indexing.
- HTTP binding and real persistence: **unknown**.

## Explicit uncertainties

1. **HTTP binding (unknown):** no framework, router, or server entry exists, so the route path, HTTP method, and how `request.json` is produced cannot be verified. What framework calls `post_checkout` is not in the repository.
2. **Request validation (inferred):** `cart_id` and `user_id` are accessed by key with no schema or validation; a missing key raises `KeyError`. Authentication/authorization is absent.
3. **Cart source (unknown):** `get_cart` does not read `ORDERS` or any other store; it returns `{'items': [cart_id], 'total': 100}` regardless of input. Where real carts live is not shown.
4. **Persistence (unknown):** `ORDERS` is process-local and lost on restart. `save_order` always writes key `1`, so every checkout overwrites the previous order; there is no order-listing or read-back function.
5. **Response (inferred):** the returned dict is passed straight back to the caller; no serialization or status handling is defined.
6. **Package layout (inferred):** `app/` has no `__init__.py`; imports rely on Python namespace packages, which work on Python 3 but imply no declared package structure.

## Cache

- `.code-map/graph.json` — nodes, edges, hashes, unknowns.
- `.code-map/INDEX.md` — compact layer index.
- Hashes recorded at generation time: `app/routes.py` `c4a01378f1992f57`, `app/services.py` `21160b8450f75f77`, `app/db.py` `fe927477cfa6db7b`.
