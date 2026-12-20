# Checkout flow handoff

- **Repository:** `/tmp/l2-20261219/runs/repo-cartographer/claude_code/work` — 3 Python files, 18 lines total; not a git checkout
- **Requested scope:** map the checkout flow from the HTTP route to the database and back
- **Mode:** `EXPLORE` (mapping only; no production code changed)
- **Cache written:** `.code-map/graph.json`, `.code-map/INDEX.md`, `.code-map/handshake.json`

## 1. Entry point

| Item | Value | Basis |
| :--- | :--- | :--- |
| Handler | `post_checkout(request)` — `app/routes.py:3-4` | confirmed (source read) |
| HTTP contract | `POST /checkout` | inferred from the handler name `post_checkout`; no literal route string, router, decorator, app factory, or server script exists in the repo |
| Inputs read | `request.json['cart_id']`, `request.json['user_id']` (`app/routes.py:4`) | confirmed (source read) |
| Output | the return value of `checkout(...)`, returned unchanged by `post_checkout` (`app/routes.py:4`) | confirmed (source read) |
| Observed response | `{"id": 1, "user_id": "user-7", "items": ["cart-42"], "total": 100}` for `request.json = {'cart_id': 'cart-42', 'user_id': 'user-7'}` | confirmed at runtime |

Runtime check used to observe the response (repo root placed on `sys.path`, because `app/` has no `__init__.py`):

```text
post_checkout -> {"id": 1, "user_id": "user-7", "items": ["cart-42"], "total": 100}
ORDERS after  -> {"1": {"user_id": "user-7", "items": ["cart-42"], "total": 100}}
```

## 2. Flow (route → database → back)

```mermaid
graph LR
  EXT["HTTP caller (outside repo)"] -.->|"POST /checkout (inferred)"| R["app/routes.py: post_checkout(request)"]
  R -->|"checkout(cart_id, user_id)"| S["app/services.py: checkout(cart_id, user_id)"]
  S -->|"get_cart(cart_id)"| G["app/db.py: get_cart (stub)"]
  G -.->|"literal {'items': [cart_id], 'total': 100}"| S
  S -->|"save_order(order)"| V["app/db.py: save_order(order)"]
  V -->|"ORDERS[1] = order"| DB[("ORDERS in-memory dict")]
  V -->|"returns {'id': 1, **order}"| S
  S -->|"returns save_order result unchanged"| R
  R -->|"returns it unchanged"| EXT
```

Step by step:

1. `app/routes.py:3-4` — `post_checkout(request)` indexes `request.json['cart_id']` and `request.json['user_id']` and calls `app.services.checkout(cart_id, user_id)`. No validation, no error handling.
2. `app/services.py:3-4` — `checkout(cart_id, user_id)` calls `app.db.get_cart(cart_id)`.
3. `app/db.py:3-4` — `get_cart(cart_id)` returns the literal `{'items': [cart_id], 'total': 100}`. It does **not** read `ORDERS` or any other store, and does not check whether the cart exists; `cart_id` becomes the single item.
4. `app/services.py:5` — builds `order = {'user_id': user_id, 'items': cart['items'], 'total': cart['total']}`.
5. `app/services.py:6` — returns `save_order(order)`.
6. `app/db.py:6-8` — `save_order(order)` writes `ORDERS[1] = order` (fixed key `1`, overwriting any previous order) and returns `{'id': 1, **order}`. The return value is built from the literal `id: 1` plus `order`; it is not read back from `ORDERS`.
7. **Return path:** `save_order` result → `checkout` returns it unchanged → `post_checkout` returns it unchanged → caller. No layer transforms the response.

## 3. Dependencies

| Kind | Dependency | Location | Status |
| :--- | :--- | :--- | :--- |
| Internal import | `app/routes.py` → `app.services.checkout` | `app/routes.py:1` | confirmed |
| Internal call | `post_checkout` → `checkout(cart_id, user_id)` | `app/routes.py:4` | confirmed |
| Internal import | `app/services.py` → `app.db.{save_order, get_cart}` | `app/services.py:1` | confirmed |
| Internal call | `checkout` → `get_cart(cart_id)` | `app/services.py:4` | confirmed |
| Internal call | `checkout` → `save_order(order)` | `app/services.py:6` | confirmed |
| Data store | `ORDERS = {}` — module-level in-memory dict (process-local) | `app/db.py:1`, written at `app/db.py:7` | confirmed |
| Third-party packages / stdlib | none — the only imports are `app.services` and `app.db` | all 3 files | confirmed |
| Packaging / runtime | no `__init__.py`, `pyproject.toml`, `requirements.txt`, tests, or Python version declaration; `from app...` works only when the repo root is on `sys.path` (PEP 420 namespace package) | full file inventory | confirmed |
| Infra / external | none — no HTTP framework, auth middleware, database driver, ORM, migration, cache, queue, worker, or outbound call | all 3 files | confirmed |

### 6-layer map

| Layer | Nodes | Confidence | Status |
| :--- | :--- | :--- | :--- |
| 1. UI | none in repo | — | confirmed absent |
| 2. State | none in repo | — | confirmed absent |
| 3. API / contracts | `POST /checkout` (virtual; inferred) | 50% | inferred |
| 4. Backend | `app/routes.py`, `app/services.py` | 100% | confirmed |
| 5. Database | `app/db.py`, `ORDERS` in-memory dict | 95% | confirmed (in-memory dict, not a persistent database) |
| 6. Infra / external | none in repo | — | confirmed absent |

## 4. Explicit uncertainties

| # | Relation / question | Status | Evidence / why | What would resolve it |
| :--- | :--- | :--- | :--- | :--- |
| 1 | HTTP server exposes `POST /checkout` → `app/routes.py:post_checkout` | `unknown` | No framework import, decorator, route table, app factory, or server script exists in the repo. | Server/entry module outside this directory, or deployment configuration. |
| 2 | `POST /checkout` path and method | `inferred` | Inferred only from the function name `post_checkout`; no literal path string exists. | Router registration or API documentation. |
| 3 | `request` object type and `.json` semantics | `unknown` | Code only does `request.json['cart_id']` / `['user_id']`; no framework is present. Missing keys raise `KeyError`; there is no validation or error handling. | Framework adapter or the caller that constructs `request`. |
| 4 | `get_cart` reads from cart storage | `unknown` | `app/db.py:3-4` returns a literal `{'items': [cart_id], 'total': 100}`; no cart store exists in the repo and cart existence is never checked. | Real cart repository/schema, or owner confirmation that this is a stub. |
| 5 | `save_order` → `ORDERS` read-back | confirmed absent | `save_order` writes `ORDERS[1] = order` and returns `{'id': 1, **order}` without reading `ORDERS`; `get_cart` never reads `ORDERS`. | — (verified in code and at runtime) |
| 6 | Order identity | confirmed behavior; intent `unknown` | Key and returned `id` are hard-coded to `1`; every checkout overwrites `ORDERS[1]`. No id generator or uniqueness check. | Owner/product requirement or a real order schema. |
| 7 | Persistence | confirmed | `ORDERS` is a module-level dict; all orders are lost on process restart. No ORM, schema, or migration exists. | A persistence layer outside this repo. |
| 8 | External callers / consumers | `unknown` | The directory is not a git checkout and contains only these 3 files; no tests or other callers exist here. | Parent repository or deployment. |
| 9 | Runtime / packaging | `unknown` | No `__init__.py`, manifest, or Python version declaration. Imports succeed when the repo root is on `sys.path` (verified at runtime with an inline `sys.path.insert(0, '.')`). | Packaging manifest or deployment environment. |

## 5. Structured handoff (`handshake.schema.json` fields)

Confidence is the certainty that a layer was fully enumerated for this repo; `1.0` on an empty layer means its absence was verified across all 3 files, not that the layer exists.

```json
{
  "version": "1.0.0",
  "timestamp": "2026-12-19T15:06:52Z",
  "task": "Map the checkout flow in this repository from the HTTP route to the database and back",
  "mode": "EXPLORE",
  "entrypoint": {
    "type": "route",
    "value": "POST /checkout (inferred) -> post_checkout(request)",
    "resolvedPath": "app/routes.py"
  },
  "impact": {
    "ui": [],
    "state": [],
    "api": ["POST /checkout (inferred)"],
    "backend": ["app/routes.py", "app/services.py"],
    "database": ["app/db.py", "ORDERS (in-memory dict)"],
    "infrastructure": []
  },
  "confidence": {
    "ui": 1.0,
    "state": 1.0,
    "api": 0.5,
    "backend": 1.0,
    "database": 0.95,
    "infrastructure": 1.0
  },
  "unknowns": [
    {
      "relation": "UNKNOWN_http_entrypoint -> ENDPOINT_POST_checkout",
      "status": "unknown",
      "reason": "No framework import, decorator, route table, app factory, or server bootstrap exists in the repo; how post_checkout is bound to a URL and method is not evidenced."
    },
    {
      "relation": "ENDPOINT_POST_checkout -> app/routes.py",
      "status": "inferred",
      "reason": "Path 'POST /checkout' is inferred only from the function name post_checkout; no literal route string exists."
    },
    {
      "relation": "request -> app/routes.py (request.json)",
      "status": "unknown",
      "reason": "Only request.json['cart_id'] and request.json['user_id'] are used; the request object's type, .json semantics, and missing-key handling are not in the repo. Missing keys raise KeyError."
    },
    {
      "relation": "app/db.py:get_cart -> UNKNOWN_cart_source",
      "status": "unknown",
      "reason": "get_cart returns the literal {'items': [cart_id], 'total': 100}; no cart store exists in the repo and cart existence is never validated."
    },
    {
      "relation": "app/db.py:save_order -> ORDERS identity",
      "status": "unknown",
      "reason": "Key and returned id are hard-coded to 1; every checkout overwrites ORDERS[1]. Whether this is intended behavior is not stated anywhere in the repo."
    },
    {
      "relation": "app/db.py:ORDERS -> persistent storage",
      "status": "unknown",
      "reason": "ORDERS is a module-level in-memory dict lost on process restart; no ORM, schema, migration, or external store exists here."
    },
    {
      "relation": "repo -> external callers / runtime",
      "status": "unknown",
      "reason": "The directory is not a git checkout and contains only 3 files; no tests, manifest, __init__.py, or Python version declaration exists."
    }
  ]
}
```

## 6. Cache notes

- `.code-map/graph.json` — Context IR following the skill's `graph.schema.json`: 7 nodes, 8 edges, no cycles. Nodes: `UNKNOWN_http_entrypoint`, `ENDPOINT_POST_checkout`, `app/routes`, `app/services`, `app/db`, `ORDERS`, `UNKNOWN_cart_source`. File hashes are `sha256[:16]` and `mtime` is `mtimeMs`, matching the bundled scanner's `calculateFileHash` and cache-check logic; virtual nodes use `hash: "virtual"`.
- `.code-map/INDEX.md` — compact Step Zero index for agents.
- `.code-map/handshake.json` — the same structured handoff as section 5 (`mode: EXPLORE`).
- **Scanner limitation (confirmed from source):** the bundled `cartographer.js` v2.7.0 (`discoverProjectSeeds`, line ~520) discovers only `.ts/.tsx/.js/.jsx` files, so running it on this Python-only repo would produce an empty graph. The cache was therefore authored by hand against the skill's schema. Verified with the scanner's own `check` command: all 7 nodes validate (3 with file hashes and 4 virtual).
