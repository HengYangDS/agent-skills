# Checkout code map

Start at `app/routes.py:3` (`post_checkout`). See the [handoff](../out.md) for the return path, example and uncertainties, and the [graph](graph.json) for file fingerprints and dependency edges.

- **API → backend (`confirmed`):** `app/routes.py:4` calls `app/services.py:3` (`checkout`). HTTP POST is `inferred` from the handler name; the URL is `unknown`.
- **Backend → data (`confirmed`):** `app/services.py:4` calls `app/db.py:3` (`get_cart`), then line 6 calls `app/db.py:6` (`save_order`). The only write is to `ORDERS[1]` in memory.
- **UI, client state and external infrastructure (`unknown`):** no bindings in the supplied files.

Validate hashes before reuse. The scanner follows JavaScript and TypeScript imports; refresh these Python edges from the source imports and call sites.
