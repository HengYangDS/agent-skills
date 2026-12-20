# auth.py hardening

## Vulnerabilities found

1. SQL injection: the username was interpolated into the query with an f-string, so `' OR '1'='1` style input could bypass the lookup.
2. Plaintext passwords: stored and compared as plain strings, with a timing-unsafe `==`.
3. No rate limiting: unlimited online password guessing.
4. Predictable session token: the token was the user id (`str(row[0])`), so anyone could forge a session for any user; nothing expired or could be revoked.
5. User enumeration by timing, no input validation, and the database connection was never closed.

## Changes

- Parameterized every query (`?` placeholders).
- Passwords hashed with `hashlib.scrypt` (n=2^14, r=8, p=1, 16-byte random salt), stored as `scrypt$n$r$p$salt$hash`, verified with `hmac.compare_digest`. Standard library only; no new dependency.
- Unknown users are checked against a dummy hash, so they take as long as a wrong password.
- Login rate limit: 10 attempts per 15 minutes per username; the counter resets on success.
- Sessions: 256-bit random token from `secrets.token_urlsafe(32)`; only its SHA-256 is stored, in a new `sessions` table with a 24-hour expiry. Added `verify_session(token)` and `logout(token)`.
- Input checks: both arguments must be non-empty strings, username at most 150 characters, password at most 1024 (caps hashing cost).
- Connections are always closed (`try/finally`). The database path can be set through `AUTH_DB` and defaults to `app.db`.
- `login(username, password)` keeps its signature and return shape `{'user_id', 'token'}`.

## Before deploying

- Existing plaintext passwords no longer match. Run `auth.migrate_plaintext_passwords()` once to rehash them in place.
- Every token issued under the old scheme (the bare user id) stops working. That is intended.
- The rate limiter counts in process memory. Behind more than one worker or process, the real limit is 10 times the number of processes; move the counter to a shared store such as Redis. Per-username limiting also lets an attacker lock a victim out for 15 minutes; add a per-client-IP limit at the web layer if that matters.
- No HTTP layer exists in this file. Whoever sets the cookie must make it `HttpOnly`, `Secure` and `SameSite=Lax` (or `Strict`), with a max-age no longer than 24 hours.
