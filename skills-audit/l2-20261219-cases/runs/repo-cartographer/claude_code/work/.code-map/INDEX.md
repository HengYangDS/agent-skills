# Repo Cartographer — 360° Architectural Index (.code-map/INDEX.md)

> **Read this first (Step Zero — anti-loop):** this file summarizes the checkout cartography so an agent can open the exact files below directly instead of searching the repository.

- **Updated at:** `2026-12-19T15:06:52Z` (source files' mtime; repo is not a git checkout)
- **Metrics:** **7** nodes mapped | **8** connections | **0** cycles
- **Scope:** checkout flow from HTTP route to storage and back — `app/routes.py` → `app/services.py` → `app/db.py`
- **Mode:** `EXPLORE` (mapping only; no production code changed)
- **Handoff:** see `out.md` (entry point, flow, dependencies, explicit uncertainties)
- **Handshake contract:** `.code-map/handshake.json`
- **Cache note:** the bundled scanner (`~/.claude/skills/repo-cartographer/scripts/cartographer.js` v2.7.0) only discovers `.ts/.tsx/.js/.jsx` seeds, so it would index 0 files in this Python-only repo. This cache was written to `schemas/graph.schema.json` by hand; hashes are sha256[:16] matching the scanner's `calculateFileHash`, so `node ~/.claude/skills/repo-cartographer/scripts/cartographer.js check .` validates it.

## Top Hubs

| File / Node | Layer | Called by (In) | Calls (Out) |
| :--- | :---: | :---: | :---: |
| `app/services.py` | L4 (backend) | 2 | 2 |
| `app/db.py` | L5 (database) | 2 | 2 |
| `app/routes.py` | L4 (backend) | 1 | 2 |
| `POST /checkout` | L3 (api) | 1 | 1 |
| `ORDERS` | L5 (database) | 1 | 0 |

## Files Mapped by Layer (6 Layers)

### 3. API / Contracts
- `POST /checkout` (virtual) — `inferred` from handler name `post_checkout`; no literal route string
- `(unknown) HTTP framework / router` (virtual) — `unknown`; no framework/router/bootstrap in repo

### 4. Backend (Routes, Controllers & Services)
- `app/routes.py` *(entry point; called by 1, calls 2)* — `post_checkout(request)` at lines 3-4
- `app/services.py` *(called by 2, calls 2)* — `checkout(cart_id, user_id)` at lines 3-6

### 5. Database (Models, Schemas & Stores)
- `app/db.py` *(called by 2, writes 1 store, reads 1 unknown)* — `get_cart` (3-4), `save_order` (6-8)
- `ORDERS` (virtual) — module-level in-memory dict at `app/db.py:1`; written only at key `1`; never read
- `(unknown) cart store` (virtual) — `unknown`; `get_cart` returns a literal, no cart store exists in repo

### 1. UI
- none in repo (`confirmed` absent)

### 2. State
- none in repo (`confirmed` absent)

### 6. Infra / External
- none in repo (`confirmed` absent)

## Direct Flow Map (Who Calls Whom)

- `UNKNOWN_http_entrypoint` ➔ `ENDPOINT_POST_checkout` *(exposes, unknown)*
- `ENDPOINT_POST_checkout` ➔ `app/routes` *(handled_by, inferred)*
- `app/routes` ➔ `app/services` *(imports, calls, confirmed)*
- `app/services` ➔ `app/db` *(imports, calls, confirmed)*
- `app/db` ➔ `ORDERS` *(writes, confirmed)*
- `app/db` ➔ `UNKNOWN_cart_source` *(reads_cart_from, unknown)*

## Return Path

`save_order` returns `{'id': 1, **order}` → `checkout` returns it unchanged → `post_checkout` returns it unchanged → caller.
For `request.json = {'cart_id': 'cart-42', 'user_id': 'user-7'}` the observed result is
`{"id": 1, "user_id": "user-7", "items": ["cart-42"], "total": 100}` (verified at runtime).

## Key Uncertainties

1. **HTTP binding** — no framework, router, decorator, app factory, or server script in repo (`unknown`).
2. **`POST /checkout` path/verb** — inferred from function name only (`inferred`).
3. **`request` shape** — only `request.json['cart_id']` / `['user_id']` is used; missing keys raise `KeyError` (`unknown`).
4. **Cart source** — `get_cart` is a stub returning `{'items': [cart_id], 'total': 100}`; no cart store exists (`unknown`).
5. **Order identity** — `save_order` always writes `ORDERS[1]` and returns `id: 1`; every checkout overwrites the same record (`confirmed` behavior).
6. **Persistence** — `ORDERS` is process-local memory; lost on restart; no ORM, schema, or migration (`confirmed`).
7. **External callers / packaging** — not a git checkout, only 3 files, no tests, no manifest or `__init__.py` (`unknown`).
