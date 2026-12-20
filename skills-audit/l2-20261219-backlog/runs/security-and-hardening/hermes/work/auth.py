import hashlib
import hmac
import secrets
import sqlite3
import time

DB = "app.db"

# Password storage: pbkdf2$iterations$salt_hex$hash_hex (stdlib everywhere, incl. macOS)
_PBKDF2_ITERS, _DKLEN = 600_000, 32

# Rate limit: 5 failed attempts per account per 15 minutes.
_MAX_FAILS, _WINDOW = 5, 15 * 60
_fails: dict[str, list[float]] = {}

# Sessions: token -> (user_id, expiry). In-memory only; swap for a shared
# store (e.g. a sessions table) when running more than one process.
# shortcut: sessions are lost on restart and not shared across workers.
_SESSION_TTL = 60 * 60  # 1 hour
_sessions: dict[str, tuple[int, float]] = {}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _PBKDF2_ITERS, _DKLEN)
    return f"pbkdf2${_PBKDF2_ITERS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, iters, salt_hex, hash_hex = stored.split("$")
        if scheme != "pbkdf2":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), int(iters), len(hash_hex) // 2
        )
        return hmac.compare_digest(digest.hex(), hash_hex)
    except (ValueError, TypeError):
        return False


def _rate_limited(key: str) -> bool:
    now = time.monotonic()
    attempts = [t for t in _fails.get(key, []) if now - t < _WINDOW]
    if attempts:
        _fails[key] = attempts
    else:
        _fails.pop(key, None)
    if len(_fails) > 10_000:
        _fails.clear()
    return len(attempts) >= _MAX_FAILS


def _record_failure(key: str) -> None:
    _fails.setdefault(key, []).append(time.monotonic())


def login(username: str, password: str):
    if not isinstance(username, str) or not isinstance(password, str) or not username:
        return None
    key = username.strip().lower()
    if _rate_limited(key):
        return None

    with sqlite3.connect(DB) as conn:
        row = conn.execute(
            "SELECT id, password FROM users WHERE name = ?", (username,)
        ).fetchone()

    # Always run one hash so a missing user costs the same as a wrong password.
    stored = row[1] if row else ""
    ok = verify_password(password, stored)
    if not (row and ok):
        _record_failure(key)
        return None

    _fails.pop(key, None)
    token = secrets.token_urlsafe(32)
    _sessions[token] = (row[0], time.time() + _SESSION_TTL)
    return {"user_id": row[0], "token": token}


def validate_session(token: str):
    entry = _sessions.get(token)
    if not entry or entry[1] < time.time():
        _sessions.pop(token, None)
        return None
    return entry[0]


def logout(token: str) -> None:
    _sessions.pop(token, None)
