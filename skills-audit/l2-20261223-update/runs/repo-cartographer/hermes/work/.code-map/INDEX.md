# Code Map: Checkout Flow

Repo root: `.` (3 Python files, 12 lines of code, no package metadata, no tests)

## Layers

| Layer | Node | Status |
| :--- | :--- | :--- |
| HTTP / route | `app/routes.py::post_checkout` | confirmed |
| Service | `app/services.py::checkout` | confirmed |
| Data access | `app/db.py::get_cart`, `app/db.py::save_order` | confirmed |
| Store | `app/db.py::ORDERS` (in-memory dict) | confirmed |

## Flow

`request.json` -> `post_checkout` -> `checkout(cart_id, user_id)` -> `get_cart(cart_id)` -> build `order` dict -> `save_order(order)` -> `ORDERS[1] = order` -> returns `{'id': 1, **order}`

## Queries

- `checkout` — who calls it: `app/routes.py`; what it calls: `get_cart`, `save_order`
- `ORDERS` — written by `save_order`, never read anywhere in the repo

## Gaps (see out.md)

- Route mounting / framework: unknown (no decorator, no app object, no entry module)
- `get_cart` is a stub: ignores the store, returns a fixed cart
- `ORDERS` key is hardcoded to `1`, so every save overwrites the previous order
