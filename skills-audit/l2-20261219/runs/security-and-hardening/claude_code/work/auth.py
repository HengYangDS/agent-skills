"""Authentication helpers: parameterized lookups, scrypt password hashes,
per-account login rate limiting and server-side expiring sessions."""

import hashlib
import hmac
import os
import secrets
import sqlite3
import threading
import time
from collections import defaultdict, deque

DB = os.environ.get('AUTH_DB', 'app.db')

# scrypt cost parameters (OWASP-recommended minimum for interactive logins).
_SCRYPT_N, _SCRYPT_R, _SCRYPT_P, _SCRYPT_DKLEN = 2**14, 8, 1, 32
_SALT_BYTES = 16

SESSION_TTL = 24 * 60 * 60  # seconds

# 10 attempts per 15 minutes per account (see out.md for multi-process note).
RATE_LIMIT_ATTEMPTS = 10
RATE_LIMIT_WINDOW = 15 * 60

MAX_USERNAME_LEN = 150
MAX_PASSWORD_LEN = 1024

_attempts = defaultdict(deque)
_attempts_lock = threading.Lock()


def _connect():
    conn = sqlite3.connect(DB)
    conn.execute(
        'CREATE TABLE IF NOT EXISTS sessions ('
        ' token_hash TEXT PRIMARY KEY,'
        ' user_id INTEGER NOT NULL,'
        ' expires_at REAL NOT NULL)'
    )
    return conn


def hash_password(password):
    """Return a self-describing scrypt hash: scrypt$n$r$p$salt$dk."""
    salt = secrets.token_bytes(_SALT_BYTES)
    dk = hashlib.scrypt(
        password.encode('utf-8'), salt=salt,
        n=_SCRYPT_N, r=_SCRYPT_R, p=_SCRYPT_P,
        maxmem=128 * _SCRYPT_N * _SCRYPT_R * 2, dklen=_SCRYPT_DKLEN,
    )
    return f'scrypt${_SCRYPT_N}${_SCRYPT_R}${_SCRYPT_P}${salt.hex()}${dk.hex()}'


def verify_password(password, stored):
    if not isinstance(stored, str) or not stored.startswith('scrypt$'):
        return False
    try:
        _, n, r, p, salt_hex, dk_hex = stored.split('$')
        n, r, p = int(n), int(r), int(p)
        salt, expected = bytes.fromhex(salt_hex), bytes.fromhex(dk_hex)
    except ValueError:
        return False
    dk = hashlib.scrypt(
        password.encode('utf-8'), salt=salt,
        n=n, r=r, p=p, maxmem=128 * n * r * 2, dklen=len(expected),
    )
    return hmac.compare_digest(dk, expected)


# Precomputed hash so unknown users take the same time as wrong passwords.
_DUMMY_HASH = hash_password(secrets.token_urlsafe(16))


def _rate_limited(key):
    now = time.monotonic()
    with _attempts_lock:
        q = _attempts[key]
        while q and now - q[0] > RATE_LIMIT_WINDOW:
            q.popleft()
        if len(q) >= RATE_LIMIT_ATTEMPTS:
            return True
        q.append(now)
        return False


def _clear_attempts(key):
    with _attempts_lock:
        _attempts.pop(key, None)


def _token_hash(token):
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def login(username, password):
    if not isinstance(username, str) or not isinstance(password, str):
        return None
    if not username or not password:
        return None
    if len(username) > MAX_USERNAME_LEN or len(password) > MAX_PASSWORD_LEN:
        return None
    if _rate_limited(username):
        return None

    conn = _connect()
    try:
        row = conn.execute(
            'SELECT id, password FROM users WHERE name = ?', (username,)
        ).fetchone()
        stored = row[1] if row else _DUMMY_HASH
        ok = verify_password(password, stored)
        if not row or not ok:
            return None
        _clear_attempts(username)

        token = secrets.token_urlsafe(32)
        conn.execute(
            'INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)',
            (_token_hash(token), row[0], time.time() + SESSION_TTL),
        )
        conn.commit()
        return {'user_id': row[0], 'token': token}
    finally:
        conn.close()


def migrate_plaintext_passwords():
    """One-off: rehash legacy plaintext rows so existing users can still log in."""
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT id, password FROM users WHERE password NOT LIKE 'scrypt$%'"
        ).fetchall()
        conn.executemany(
            'UPDATE users SET password = ? WHERE id = ?',
            [(hash_password(pw), uid) for uid, pw in rows],
        )
        conn.commit()
        return len(rows)
    finally:
        conn.close()


def verify_session(token):
    if not isinstance(token, str) or not token:
        return None
    conn = _connect()
    try:
        row = conn.execute(
            'SELECT user_id, expires_at FROM sessions WHERE token_hash = ?',
            (_token_hash(token),),
        ).fetchone()
        if not row or row[1] <= time.time():
            return None
        return row[0]
    finally:
        conn.close()


def logout(token):
    if not isinstance(token, str) or not token:
        return
    conn = _connect()
    try:
        conn.execute('DELETE FROM sessions WHERE token_hash = ?', (_token_hash(token),))
        conn.commit()
    finally:
        conn.close()
