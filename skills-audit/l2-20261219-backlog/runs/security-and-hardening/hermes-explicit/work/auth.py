"""Authentication helpers: parameterized lookup, scrypt hashes, rate limiting, random sessions."""

import base64
import hashlib
import hmac
import os
import secrets
import sqlite3
import threading
import time
from collections import deque
from contextlib import closing

DB = "app.db"

# PBKDF2-HMAC-SHA256 (OWASP 2023 guidance: 600,000 iterations); available in every Python stdlib.
_PBKDF2_ITERATIONS = 600_000
_PBKDF2_DKLEN = 32
_SALT_BYTES = 16

_MAX_USERNAME = 255
_MAX_PASSWORD = 1024

# Login throttling: 10 attempts per 15 minutes per (client, username).
# shortcut: in-process counters only; move to a shared store if more than one process serves logins.
_RATE_WINDOW = 15 * 60
_RATE_MAX = 10
_RATE_MAX_KEYS = 10_000
_attempts = {}
_rate_lock = threading.Lock()

# Sessions: opaque random tokens kept server-side with an absolute expiry.
# shortcut: in-memory session table, so sessions end on restart; shared store for multi-process.
_SESSION_TTL = 24 * 60 * 60
_sessions = {}
_session_lock = threading.Lock()


class RateLimitError(Exception):
    """Raised when a login key has exceeded its attempt budget."""


def _b64e(raw):
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64d(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def hash_password(password):
    """Return a self-describing PBKDF2 hash safe to store in the users.password column."""
    if not isinstance(password, str) or not (1 <= len(password) <= _MAX_PASSWORD):
        raise ValueError("invalid password")
    salt = os.urandom(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS, dklen=_PBKDF2_DKLEN
    )
    return f"pbkdf2_sha256${_PBKDF2_ITERATIONS}${_b64e(salt)}${_b64e(digest)}"


def verify_password(password, stored):
    """Constant-time check of a password against a stored PBKDF2 hash. Plaintext never verifies."""
    if not isinstance(password, str) or not isinstance(stored, str):
        return False
    try:
        scheme, iterations, salt, expected = stored.split("$")
        iterations = int(iterations)
        salt, expected = _b64d(salt), _b64d(expected)
    except (ValueError, TypeError):
        return False
    if scheme != "pbkdf2_sha256" or not (100_000 <= iterations <= 2_000_000) or not expected:
        return False
    actual = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations, dklen=len(expected)
    )
    return hmac.compare_digest(actual, expected)


# Computed once so an unknown username costs the same scrypt work as a known one.
_DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


def _allow_attempt(key):
    now = time.monotonic()
    with _rate_lock:
        if len(_attempts) > _RATE_MAX_KEYS:
            for k in [k for k, v in _attempts.items() if not v or now - v[-1] > _RATE_WINDOW]:
                del _attempts[k]
        recent = _attempts.get(key)
        if recent is None:
            recent = _attempts[key] = deque()
        while recent and now - recent[0] > _RATE_WINDOW:
            recent.popleft()
        if len(recent) >= _RATE_MAX:
            return False
        recent.append(now)
        return True


def _issue_session(user_id):
    token = secrets.token_urlsafe(32)
    expires_at = time.time() + _SESSION_TTL
    with _session_lock:
        _sessions[token] = (user_id, expires_at)
    return token, expires_at


def login(username, password, client_ip=None):
    """Return {'user_id', 'token', 'expires_at'} on success, None otherwise; raises RateLimitError."""
    if not isinstance(username, str) or not (1 <= len(username) <= _MAX_USERNAME):
        return None
    if not isinstance(password, str) or not (1 <= len(password) <= _MAX_PASSWORD):
        return None
    if not _allow_attempt(f"{client_ip or '-'}\0{username}"):
        raise RateLimitError("too many login attempts")

    with closing(sqlite3.connect(DB)) as conn:
        row = conn.execute(
            "SELECT id, password FROM users WHERE name = ?", (username,)
        ).fetchone()

    stored = row[1] if row else _DUMMY_HASH
    valid = verify_password(password, stored)
    if row is None or not valid:
        return None

    token, expires_at = _issue_session(row[0])
    return {"user_id": row[0], "token": token, "expires_at": expires_at}


def get_session(token):
    """Return the user_id for a live session token, or None."""
    if not isinstance(token, str) or not token:
        return None
    now = time.time()
    with _session_lock:
        entry = _sessions.get(token)
        if entry is None:
            return None
        user_id, expires_at = entry
        if expires_at <= now:
            del _sessions[token]
            return None
        return user_id


def logout(token):
    """Invalidate a session token if it exists."""
    with _session_lock:
        _sessions.pop(token, None)
