# Code map index

## Checkout

- Entry point: `app/routes.py` -> `post_checkout(request)`
- Service: `app/services.py` -> `checkout(cart_id, user_id)`
- Data access: `app/db.py` -> `get_cart(cart_id)`, `save_order(order)`
- Store: `app/db.py` -> module-level `ORDERS` dictionary
- Return path: `save_order` -> `checkout` -> `post_checkout`

## Direct flow

`post_checkout` -> `checkout` -> `get_cart` -> `save_order` -> `ORDERS`

The HTTP route registration is not present in the repository. The persistence
layer is process-local memory rather than an external database.
