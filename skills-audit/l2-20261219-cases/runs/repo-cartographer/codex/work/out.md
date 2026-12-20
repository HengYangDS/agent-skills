# Checkout handoff

**Entry point (`confirmed`):** `post_checkout(request)` in `app/routes.py:3` is the first observable handler. The trace ends at a Python dictionary, not a database server. Every checkout in the same process replaces the previous order at `ORDERS[1]`.

## Flow and dependencies

All arrows show `confirmed` calls, writes or returns. The HTTP binding is outside this diagram.

```mermaid
sequenceDiagram
    participant Route as app.routes.post_checkout
    participant Service as app.services.checkout
    participant DB as app.db
    Route->>Service: checkout(cart_id, user_id)
    Service->>DB: get_cart(cart_id)
    DB-->>Service: items = [cart_id], total = 100
    Service->>DB: save_order(order)
    DB->>DB: ORDERS[1] = order
    DB-->>Service: id = 1 plus order fields
    Service-->>Route: Same dictionary
```

1. **Request.** `app/routes.py:1` imports `checkout`. Line 4 reads `cart_id` and `user_id` from `request.json` and passes them in that order. A missing key in a plain dictionary raises `KeyError` before the service runs.
2. **Cart and order.** `app/services.py:1` imports `get_cart` and `save_order`. `get_cart` builds a cart from the ID and a fixed total rather than fetching stored items (`app/db.py:3`). The service combines the supplied `user_id` with the cart's `items` and `total` (`app/services.py:4`). It does not store `cart_id` as a separate field.
3. **Write and return.** `save_order` stores the order without an ID in the module-level `ORDERS` dictionary (`app/db.py:1`, `app/db.py:6`). It returns a new dictionary with `id` added. Both `checkout` (`app/services.py:6`) and `post_checkout` (`app/routes.py:4`) return that result unchanged.

**Direct check.** Calling the handler with `request.json = {"cart_id": 7, "user_id": 42}` returned `{"id": 1, "user_id": 42, "items": [7], "total": 100}`. A second call with cart `8` and user `43` left only the second order in `ORDERS`. This tested the Python handler, not an HTTP request.

## Uncertainties

- `inferred` — The name `post_checkout` suggests HTTP POST. No route registration establishes the method or URL. Check the server's route table before calling it over HTTP.
- `unknown` — No HTTP adapter or middleware is shown. Authentication, cart ownership checks, input validation, response encoding, status codes and error mapping require that code or an HTTP integration test. The handler itself takes `user_id` from the request body.
- `unknown` — No caller, client state, durable storage or payment integration is visible in this snapshot. The in-memory write confirms neither a persistent order nor a charge. Those claims need the relevant client, storage or payment implementation.
