# Checkout

[Handoff and return path](../out.md) · [File graph](graph.json)

| Layer | Evidence |
| --- | --- |
| UI and client state | Unknown |
| HTTP | POST inferred from handler name. URL unknown. |
| Handler | app/routes.py:3 post_checkout → checkout |
| Service | app/services.py:3 checkout → get_cart, then save_order |
| Storage | app/db.py:3,6 synthetic cart and in-memory ORDERS[1] |
| Infrastructure | No external calls observed |

All Python calls are confirmed. Check file hashes before reuse.
