# auth.py hardening changes

- **SQL injection fixed**: the login query now uses a bound parameter (`WHERE name = ?`) instead of an f-string.
- **Password hashing**: passwords are stored and checked as salted PBKDF2-HMAC-SHA256 hashes (600,000 iterations), compared in constant time. `hash_password()` creates hashes; plaintext rows no longer verify, so existing `users.password` values must be migrated.
- **Timing / user enumeration**: unknown usernames still run a dummy hash, so response time does not reveal whether an account exists; login failures return `None` for both cases.
- **Rate limiting**: 10 attempts per 15 minutes per `(client_ip, username)`, raising `RateLimitError` when exceeded. In-process only; use a shared store with more than one process.
- **Safer sessions**: tokens are `secrets.token_urlsafe(32)` instead of the user id, stored server-side with a 24-hour expiry; `get_session()` validates expiry and `logout()` revokes. In-memory only, so sessions end on restart.
- **Input validation and cleanup**: username and password must be bounded strings (1–255 / 1–1024 chars), and the database connection is always closed via `closing()`.
