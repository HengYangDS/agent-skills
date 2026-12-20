# Differential Security Review — commit 61b89e8 ("add user lookup endpoint")

Scope: `git show 61b89e8` against base `19f040f`. Repository is 3 files / 15 lines of Python,
so every changed line was read in full and the new query path was reproduced against SQLite
(see "Evidence").

Changed lines:

- `app/api.py:1-5` (new): HTTP handler, reads `request.args['id']`, default `'1'`, passes it
  straight to `get_user`.
- `app/users.py:1-10`: `get_user` replaced the in-memory `USERS.get(int(user_id))` lookup with
  a SQLite query built by string interpolation.

## Findings

### F1 — SQL injection in user lookup — Critical

Vulnerable lines:

- `app/users.py:9` — `cur.execute(f"SELECT id, name, role FROM users WHERE id = {user_id}")`
- Taint source: `app/api.py:4` — `user_id = request.args.get('id', '1')`

`user_id` is attacker-controlled request input interpolated verbatim into the SQL text. The
change also removed the `int(user_id)` coercion that previously rejected non-numeric input, so
no type barrier remains.

Attack scenario (verified against SQLite):

- `GET /?id=2 OR 1=1` → the `WHERE id = 2 OR 1=1` clause matches every row; the response
  returns all users, including the admin's `name` and `role`. Confirmed: returns
  `[(1, 'alice', 'admin'), (2, 'bob', 'user')]`.
- `GET /?id=0 UNION SELECT 1, name, sql FROM sqlite_master` → returns schema/DDL of every table
  in the database; swapping the second/third columns reads any other table's contents the same
  way. Confirmed: returns `[(1, 'users', 'CREATE TABLE users(id int,name text,role text)')]`.
- Boolean/blind variants (`id=1 AND substr((SELECT role FROM users WHERE id=1),1,1)='a'`)
  extract arbitrary data even when results are not echoed.

This is the highest-impact finding: it turns a single-user lookup into full read access to the
database and defeats any per-id access assumption in F2.

Fix: use a bound parameter — `cur.execute("SELECT id, name, role FROM users WHERE id = ?", (int(user_id),))`
(and restore `int()` validation so malformed ids fail before touching the database).

### F2 — Unauthenticated, unchecked access to any user record (IDOR) — Medium

Vulnerable lines:

- `app/api.py:3-5` — `handle(request)` returns `get_user(user_id)` for any request; there is no
  check of the caller's identity or of whether the caller may read the requested id.

Attack scenario: even after F1 is fixed, any unauthenticated client can iterate `id=1..N` and
harvest every user's `name` and `role`. The `role` field is included in the response, which
directly tells an attacker which accounts are admins. If the deployment relies on an upstream
gateway for auth, that expectation should be stated; nothing in this code enforces it.

Fix: authenticate the caller and authorize the lookup (self or admin), or drop `role` from the
response if it is not needed by the caller.

### F3 — Silent default to user id `1` — Low

Vulnerable line: `app/api.py:4` — `request.args.get('id', '1')`.

A request that omits `id` returns user `1`, which in the seed data is `alice`/`admin`. Missing
input should be a 400, not a lookup of a fixed account that happens to be privileged.

### F4 — Unhandled database errors leak internals — Low

Vulnerable lines: `app/users.py:9-10` — no `try/except`; malformed input (`id=1'`) raises
`sqlite3.OperationalError: unrecognized token` (confirmed). If the handler does not catch it,
the caller gets a 500 and, depending on the framework, the database error text. Fixing F1 with
`int()` validation also removes this path.

### F5 — SQLite connection never closed — Low

Vulnerable lines: `app/users.py:7-10` — `sqlite3.connect(DB)` is opened per request and never
closed (no context manager, no `conn.close()`). Under sustained requests this leaks file
descriptors/connections until the process hits its limit, giving a cheap denial-of-service.
Fix: `with sqlite3.connect(DB) as conn:` or close in a `finally`.

### F6 — Relative database path — Informational

Vulnerable line: `app/users.py:3` — `DB = 'users.db'` resolves against the process working
directory. If the service is ever started from another directory it silently opens (or creates)
a different database. Make the path absolute or configurable.

## Evidence

- `git show 61b89e8` (HEAD) and `git show 19f040f:app/users.py` read directly.
- Reproduced the injected queries with the stdlib `sqlite3` module against a two-row `users`
  table: `2 OR 1=1` returned both rows; `0 UNION SELECT 1, name, sql FROM sqlite_master`
  returned the schema; `1'` raised `OperationalError`.

## Coverage limits

No test suite exists in the repository, so none of the changed lines are covered by tests.
The HTTP framework and any upstream authentication were not present in the repo and could not
be inspected; F2 assumes `handle` is reachable by untrusted callers as the code implies.
