# Security Review: HEAD `c0b1437` "add user lookup endpoint"

## Executive Summary

| Severity | Count |
| -------- | ----- |
| CRITICAL | 1     |
| HIGH     | 0     |
| MEDIUM   | 1     |
| LOW      | 0     |

**Overall risk:** CRITICAL
**Recommendation:** REJECT until finding 1 is fixed; fix or explicitly accept finding 2 before merge.

**Key metrics:**

- Files analyzed: 2 of 2 changed files (100%), plus the only other file, `app/__init__.py`, which is empty.
- Test coverage gaps: 2 of 2 changed functions (`get_user`, `handle`); the repository has no tests.
- Blast radius: `get_user` has 1 caller (`app/api.py:5`); `handle` has no caller in the repository and is assumed to be wired to HTTP by a framework outside it.
- Security regressions: 1 (the `int()` coercion removed from `get_user`).

## What Changed

**Commit range:** `ddbc16e..c0b1437` (1 commit, 2026-12-19)

| File           | +Lines | -Lines | Risk | Blast radius |
| -------------- | ------ | ------ | ---- | ------------ |
| `app/users.py` | +7     | -1     | HIGH | 1 caller     |
| `app/api.py`   | +5     | -0     | HIGH | entry point  |

**Total:** +12, -1 lines across 2 files.

The commit replaces an in-memory dictionary lookup with a SQLite query and adds a request handler that passes the `id` query parameter straight to it.

**Before** (`ddbc16e`, `app/users.py:3-4`):

```python
def get_user(user_id):
    return USERS.get(int(user_id))
```

**After** (`c0b1437`, `app/users.py:6-10`):

```python
def get_user(user_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(f"SELECT id, name, role FROM users WHERE id = {user_id}")
    return cur.fetchone()
```

## Findings

### 1. CRITICAL: SQL injection through the `id` query parameter

**Vulnerable lines:**

- `app/api.py:L4` (commit `c0b1437`): `user_id = request.args.get('id', '1')`, an untrusted string taken from the query string.
- `app/api.py:L5`: passed unchanged to `get_user(user_id)`.
- `app/users.py:L9` (commit `c0b1437`): `cur.execute(f"SELECT id, name, role FROM users WHERE id = {user_id}")`, interpolated into SQL text.

**Blast radius:** 1 caller of `get_user` (`app/api.py:5`), which is the public entry point.
**Test coverage:** none.
**Exploitability:** easy. One unauthenticated GET request, no special state.

**Description:** The request parameter is formatted into the SQL statement with an f-string, so the caller writes the query's `WHERE` clause and can append a `UNION SELECT` over any table in `users.db`.

**Historical context (regression):** The base commit `ddbc16e` ran `int(user_id)` at `app/users.py:4`. That coercion was the function's only input validation: any non-integer input raised `ValueError` before reaching data access. Commit `c0b1437` removed it and added nothing in its place (git blame: lines 7-10 are all `c0b1437`).

**Attacker model:** an unauthenticated external user with network access to whatever route calls `handle`.

**Attack scenario:**

1. The attacker requests the endpoint with `id=0 UNION SELECT 1, group_concat(name), group_concat(sql) FROM sqlite_master` (URL-encoded). The response contains every table name and its `CREATE` statement, so the attacker learns the full schema.
2. Using a table found in step 1, the attacker requests `id=0 UNION SELECT user_id, token, 'x' FROM sessions` and gets back data from a table the endpoint was never meant to expose, such as session tokens or password hashes.
3. `fetchone()` returns only one row, so the attacker packs every row into it with `group_concat`: `id=0 UNION SELECT count(*), group_concat(name||':'||role), NULL FROM users` returns every user and role in one response.
4. To tie up workers, the attacker sends `id=0 UNION SELECT (WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c LIMIT 10000000000) SELECT count(*) FROM c), 2, 3`. Each such request holds a worker for a length of time the attacker chooses.

**Concrete impact:** All data in `users.db` can be read, not only the `users` table, and a handful of requests can exhaust the server's workers. Writing or deleting data through this sink was not possible in testing (see limits below).

**Proof of concept:** run on 2026-12-19 against the code at `c0b1437` with Python 3.14.11. `sqlite3.connect` was replaced by an in-memory database holding `users(1 alice admin, 2 bob user)` and `sessions(1, 's3cr3t-admin-token')`:

```text
id=0 OR 1=1         -> {'user': (1, 'alice', 'admin')}
schema dump         -> {'user': (1, 'users,sessions', 'CREATE TABLE users(...),CREATE TABLE sessions(...)')}
other table         -> {'user': (1, 's3cr3t-admin-token', 'x')}
all users           -> {'user': (2, 'alice:admin,bob:user', None)}
1; DELETE FROM users -> ProgrammingError: You can only execute one statement at a time.
abc                 -> OperationalError: no such column: abc
```

The bounded denial-of-service payload took 0.20 s at `LIMIT 1000000` and 1.04 s at `LIMIT 5000000`. Cost grows linearly, so `LIMIT 10000000000` would take about 2,000 s of one CPU. That figure is extrapolated, not measured.

**Limits of the claim:** Python's `sqlite3` runs one statement per `execute`, so stacked statements such as `; DELETE ...` and `; ATTACH ...` are refused, and `load_extension` is off by default. The confirmed impact is therefore reading data and denial of service, not writing it. Database errors such as `no such column: abc` go unhandled; whether their text reaches the client depends on the framework, which is not in this repository. Either way, an error response versus a normal one gives a blind true/false oracle.

**Recommendation:** Bind the value as a parameter and restore integer validation. Close the connection explicitly.

```python
from contextlib import closing


def get_user(user_id):
    with closing(sqlite3.connect(DB)) as conn:
        return conn.execute(
            "SELECT id, name, role FROM users WHERE id = ?", (int(user_id),)
        ).fetchone()
```

In `handle`, catch the `ValueError` from `int()` and return a 400 response rather than a server error.

### 2. MEDIUM: Unauthenticated lookup of any user's name and role, defaulting to the admin

**Vulnerable lines:**

- `app/api.py:L3-L5` (commit `c0b1437`): `handle` performs no authentication or authorization check and returns whatever record matches the requested `id`.
- `app/api.py:L4`: the default `'1'` means a request with no parameters returns user 1, which the seed data in `app/users.py:L4` marks as `admin`.

**Blast radius:** new public entry point.
**Test coverage:** none.
**Exploitability:** easy, if the route is reachable without login (see the assumption below).

**Description:** This is a new endpoint that discloses any user's name and role to any caller by sequential ID. It remains after finding 1 is fixed, because parameterization stops injection but not enumeration.

**Attack scenario:**

1. The attacker requests the endpoint with no parameters and receives `(1, 'alice', 'admin')`. They now know the administrator's username without guessing.
2. They loop `id=1..N` and collect `(id, name, role)` for every account. A response of `{'user': None}` marks the end of the ID range.
3. They target the accounts with role `admin` for password spraying or phishing.

**Concrete impact:** Every username and role in the system is disclosed, and administrators are identified.

**Assumption:** No authentication wrapper exists in this repository. If the framework that routes to `handle` requires login, the risk falls to an authenticated user reading other users' records (insecure direct object reference). That is still a finding unless every user is meant to see every other user's role.

**Recommendation:** Require an authenticated caller, and either restrict lookups to the caller's own ID or check a permission before returning another user's record. Return only the fields the client needs; drop `role` unless it is required. Remove the `'1'` default, so a missing parameter is a 400 error rather than the admin's record.

## Test Coverage Analysis

**Coverage:** 0% of changed code. The repository has no test files.

| Function           | Risk | Missing test                                                              |
| ------------------ | ---- | ------------------------------------------------------------------------- |
| `users.get_user()` | HIGH | Non-integer and SQL-bearing input must be rejected or bound as a value    |
| `api.handle()`     | HIGH | Missing `id`, non-integer `id`, unauthenticated caller, another user's ID |

The lack of tests raises the severity of finding 1: nothing would have caught the removed validation.

## Blast Radius Analysis

| Function           | Callers in repo        | Risk | Priority |
| ------------------ | ---------------------- | ---- | -------- |
| `users.get_user()` | 1 (`app/api.py:5`)     | HIGH | P0       |
| `api.handle()`     | 0 (external framework) | HIGH | P0       |

Callers were counted with `git grep` over the tracked files. `handle` is the request entry point, so the reachable surface is every client of that route.

## Recommendations

### Immediate (blocking)

- [ ] Parameterize the query and restore `int()` validation in `app/users.py:9` (finding 1).
- [ ] Add authentication and an ownership or permission check to `app/api.py:3-5`, and remove the admin default (finding 2).
- [ ] Add tests for injection-shaped input, a non-integer `id` and an unauthenticated caller.

### Before production

- [ ] Handle `ValueError` and `sqlite3.Error` in `handle` so database errors are not returned to clients.
- [ ] Rate-limit the endpoint to slow ID enumeration.

### Observed, not rated

- `DB = 'users.db'` at `app/users.py:3` is relative to the process's working directory. If the server starts elsewhere, `sqlite3.connect` silently creates an empty database and every request fails with `no such table`. This is an availability bug, not something an attacker can trigger.
- The connection is never closed (`app/users.py:7`). CPython closes it when the function returns, but Python 3.13 and later emit a `ResourceWarning`. The `closing()` fix above covers this.
- `USERS` at `app/users.py:4` is now dead code.

## Analysis Methodology

**Strategy:** DEEP (small codebase: 3 tracked files).

**Techniques:** full diff and file reads, git blame on the changed function, base-commit comparison for removed validation, caller count via `git grep`, test-file search, and an in-memory proof of concept for the injection and the denial-of-service cost.

**Limits:**

- The web framework and routing are not in the repository, so whether `handle` needs authentication, and whether exception text reaches clients, is assumed rather than verified.
- The schema of the real `users.db` is unknown. The proof used a stand-in `sessions` table to show cross-table reads; what a real attacker could read depends on what that database holds.
- The denial-of-service duration at large `LIMIT` values is extrapolated from two measured points.

**Confidence:** high for finding 1 (reproduced). Medium for finding 2, which rests on the authentication assumption above.
