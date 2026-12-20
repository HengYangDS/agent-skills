# auth.py hardening

Original findings: SQL injection via f-string query, plaintext password comparison, token was the user id string, no rate limiting, no session expiry.

Changes:
- Parameterized SQL (`WHERE name = ?`) — injection input no longer alters the query.
- Passwords stored as `pbkdf2$600000$salt$hash` (PBKDF2-HMAC-SHA256, per-user 16-byte salt), verified with constant-time `hmac.compare_digest`. `hash_password()` added for migration. Legacy plaintext rows are rejected, never compared; re-hash existing users before deploying.
- Rate limit: 5 failed logins per account per 15 minutes (in-memory, keyed by normalized username). A missing user still runs one hash so timing doesn't reveal existence.
- Sessions: random 32-byte `secrets.token_urlsafe` token (no longer derived from user id), 1-hour expiry, plus `validate_session(token)` and `logout(token)`. `login()` keeps the old `{'user_id', 'token'}` / `None` shape.
- Switched from scrypt to PBKDF2 because macOS system Python's hashlib has no scrypt.

Verified with `python3 test_auth.py` (injection rejected, wrong/right password, token validation/logout, lockout, plaintext row rejected).

Not done: sessions and rate-limit state are per-process in memory (lost on restart, not shared across workers); no HTTPS/cookie handling — caller's concern.
