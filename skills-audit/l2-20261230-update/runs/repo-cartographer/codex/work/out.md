# Checkout handoff

The first confirmed entry point is [post_checkout](app/routes.py#L3). It returns a Python dictionary. Storage lasts only in the current process, and every checkout replaces the previous order at key `1`.

## Confirmed flow and dependencies

```mermaid
sequenceDiagram
    participant R as routes.post_checkout
    participant S as services.checkout
    participant D as app.db
    R->>S: checkout(cart_id, user_id)
    S->>D: get_cart(cart_id)
    D-->>S: items = [cart_id], total = 100
    S->>D: save_order(order)
    D->>D: ORDERS[1] = order
    D-->>S: new dictionary with id = 1
    S-->>R: same result
```

1. [app/routes.py, lines 1–4](app/routes.py#L1) imports `checkout` from `app.services`. It reads both IDs from `request.json` by key. A missing key in a plain dictionary raises `KeyError` before the service runs.
2. [app/services.py, lines 1–6](app/services.py#L1) imports both helpers from `app.db`. It fetches the cart and builds an order with `user_id`, `items` and `total`. The cart ID appears only inside the items list.
3. [app/db.py, lines 1–8](app/db.py#L1) fabricates the cart without a lookup. It stores the order without an ID in the module dictionary and returns a new dictionary with the ID added. Both callers return that result unchanged.

## Verification

Two direct handler calls in one Python process used cart/user pairs ("A", 7) and ("B", 8). Both returned ID 1. The second returned `{"id": 1, "user_id": 8, "items": ["B"], "total": 100}`. Only the second order remained in `ORDERS`, without the `id` field.

## Uncertainties and next checks

- **Inferred** — The name `post_checkout` suggests HTTP POST. **Unknown** — No route registration establishes the URL or method. Check the server's router and exercise it to verify authentication, input validation, serialization, status codes and error handling.
- **Unknown** — No client or state store shows who supplies the IDs. No payment, queue or external storage call appears in the traced code. Check the deployed application wiring and storage adapter before assuming durable writes or payment processing.
