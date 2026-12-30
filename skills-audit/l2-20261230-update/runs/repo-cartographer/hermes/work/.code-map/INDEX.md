# Code Map — Checkout flow

## Layers

- UI: none
- State: none
- API (astronave/route): `app/routes.py` — `post_checkout` (inferred `POST /checkout`)
- Backend: `app/services.py` — `checkout`
- Database: `app/db.py` — `get_cart`, `save_order`, `ORDERS` (in-memory dict)
- Infra: none

## Quem chama quem

- `app/routes.py:post_checkout` -> `app/services.py:checkout`
- `app/services.py:checkout` -> `app/db.py:get_cart`, `app/db.py:save_order`
- `app/db.py:save_order` -> `ORDERS[1]`
