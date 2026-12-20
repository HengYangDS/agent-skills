# Login hardening

- **SQL:** Bind all values with SQLite placeholders. `login(username, password)` still returns `{"user_id": ..., "token": ...}` on success and `None` for rejected attempts.
- **Passwords:** Store `hash_password(password)` in `users.password`. Each record uses scrypt with a fresh salt and constant-time verification. Migrate existing plaintext records offline or require a reset before rollout; login accepts hashes only.
- **Rate limit:** Allow 10 attempts per username in a rolling 15-minute window, including successes. Workers sharing the SQLite file share the limit. Two concurrent connections competing for the last slot issued one session in a temporary database.
- **Sessions:** Issue a random 32-byte token and store only its SHA-256 digest. Use `validate_session(token)` for the user ID and `logout(token)` to revoke it. Sessions expire after 30 minutes or end on password update or account deletion.

First use requires a writable SQLite database with `users(id, name, password)` and permission to create tables, indexes and triggers. For browser clients, send the token only over HTTPS in a `Secure`, `HttpOnly`, `SameSite=Lax` cookie.
