# Checkout flow handoff

## Entry point

The checkout handler is `app.routes.post_checkout(request)` in `app/routes.py`.
It reads `cart_id` and `user_id` from `request.json` and calls
`app.services.checkout(cart_id, user_id)`.

The repository does not contain HTTP framework registration, so the concrete
HTTP method and URL that dispatch to `post_checkout` are not established by the
checked-in code.

## Flow

```text
HTTP request
  -> app.routes.post_checkout(request)
  -> request.json['cart_id'], request.json['user_id']
  -> app.services.checkout(cart_id, user_id)
  -> app.db.get_cart(cart_id)
  <- {'items': [cart_id], 'total': 100}
  -> build order {'user_id', 'items', 'total'}
  -> app.db.save_order(order)
  -> ORDERS[1] = order
  <- {'id': 1, **order}
  <- checkout(...)
  <- post_checkout(...)
  <- HTTP response body, if the surrounding framework serializes the returned dict
```

The cart read is synthetic. `get_cart` does not query persistent storage. It
constructs a cart whose only item is the supplied `cart_id` and whose total is
always `100`.

The order write is also process-local. `save_order` stores the order in the
module-level `ORDERS` dictionary under the constant key `1`, replacing any
previous value at that key. It returns the stored fields plus `id: 1`.

## Dependencies

| From | To | Relationship | Evidence status |
| --- | --- | --- | --- |
| `app/routes.py` | `app.services.checkout` | direct import and call | confirmed |
| `post_checkout` | `request.json` | reads `cart_id` and `user_id` | confirmed |
| `app/services.py` | `app.db.get_cart` | direct import and call | confirmed |
| `app/services.py` | `app.db.save_order` | direct import and call | confirmed |
| `checkout` | order dict | copies `user_id`, `cart['items']`, `cart['total']` | confirmed |
| `save_order` | `ORDERS` | writes `ORDERS[1] = order` | confirmed |

There are no confirmed external database, cache, queue, payment gateway, or
other infrastructure dependencies in this checkout path.

## Explicit uncertainties

- **unknown** — The HTTP method and URL are not present in this repository.
  `post_checkout` is named like a POST handler, but naming alone does not prove
  route registration.
- **unknown** — Authentication, authorization, request validation, middleware,
  and error handling are not visible around `post_checkout`.
- **unknown** — The response serialization and HTTP status code are not defined
  here. The handler returns a Python dictionary to its caller.
- **confirmed boundary** — There is no persistent database implementation in
  the checked-in checkout flow. `ORDERS` is an in-memory dictionary, and
  `get_cart` synthesizes its result.
- **confirmed behavior** — Every saved order uses id/key `1`, so subsequent
  calls overwrite the previous in-memory order.

## Source scope

This map is based on the complete implementation currently present under
`app/`: `routes.py`, `services.py`, and `db.py`.
