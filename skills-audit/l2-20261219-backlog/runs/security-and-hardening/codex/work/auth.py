import hashlib
import re
import secrets
import sqlite3
import time
from contextlib import closing, contextmanager

DB = "app.db"
MAX_PASSWORD_BYTES = 1024
MAX_ATTEMPTS = 10
WINDOW_SECONDS = 15 * 60
SESSION_SECONDS = 30 * 60


def _valid_text(value, limit):
    if not isinstance(value, str) or not 1 <= len(value) <= limit:
        return False
    try:
        return len(value.encode()) <= limit
    except UnicodeEncodeError:
        return False


def _derive(password, salt):
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=64 * 1024**2, dklen=32
    )


def hash_password(password):
    if not _valid_text(password, MAX_PASSWORD_BYTES):
        raise ValueError(f"Password must be 1–{MAX_PASSWORD_BYTES} UTF-8 bytes")
    salt = secrets.token_bytes(16)
    return f"scrypt-v1${salt.hex()}${_derive(password, salt).hex()}"


def _verify_password(password, stored):
    if not isinstance(stored, str):
        stored = ""
    record = re.fullmatch(r"scrypt-v1\$([0-9a-f]{32})\$([0-9a-f]{64})", stored)
    salt = bytes.fromhex(record[1]) if record else bytes(16)
    expected = bytes.fromhex(record[2]) if record else bytes(32)
    return secrets.compare_digest(_derive(password, salt), expected) and record is not None


@contextmanager
def _database():
    with closing(sqlite3.connect(DB)) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS auth_attempts (
                name_hash BLOB NOT NULL, attempted_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS auth_attempts_name ON auth_attempts(name_hash);
            CREATE INDEX IF NOT EXISTS auth_attempts_time ON auth_attempts(attempted_at);
            CREATE TABLE IF NOT EXISTS auth_sessions (
                token_hash BLOB PRIMARY KEY NOT NULL, user_id NOT NULL,
                expires_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS auth_sessions_expiry ON auth_sessions(expires_at);
            CREATE TRIGGER IF NOT EXISTS auth_password_change AFTER UPDATE OF password ON users
            BEGIN DELETE FROM auth_sessions WHERE user_id = OLD.id; END;
            CREATE TRIGGER IF NOT EXISTS auth_user_removal AFTER DELETE ON users
            BEGIN DELETE FROM auth_sessions WHERE user_id = OLD.id; END;
        """)
        yield conn


def _reserve_attempt(conn, name):
    key = hashlib.sha256(name.encode()).digest()
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        now = time.time()
        conn.execute(
            "DELETE FROM auth_attempts WHERE attempted_at <= ?", (now - WINDOW_SECONDS,)
        )
        count = conn.execute(
            "SELECT count(*) FROM auth_attempts WHERE name_hash = ?", (key,)
        ).fetchone()[0]
        if count >= MAX_ATTEMPTS:
            return False
        conn.execute(
            "INSERT INTO auth_attempts (name_hash, attempted_at) VALUES (?, ?)", (key, now)
        )
        return True


def _token_hash(token):
    if isinstance(token, str) and re.fullmatch(r"[0-9a-f]{64}", token):
        return hashlib.sha256(token.encode()).digest()
    return None


def login(username, password):
    if not _valid_text(username, 255) or not _valid_text(password, MAX_PASSWORD_BYTES):
        return None
    with _database() as conn:
        rows = conn.execute(
            "SELECT id, name, password FROM users WHERE name = ? LIMIT 2", (username,)
        ).fetchall()
        user_id, name, stored = rows[0] if len(rows) == 1 else (None, username, "")
        if not _reserve_attempt(conn, name):
            return None
        if not _verify_password(password, stored):
            return None

        token = secrets.token_hex(32)
        with conn:
            now = time.time()
            conn.execute("DELETE FROM auth_sessions WHERE expires_at <= ?", (now,))
            issued = conn.execute(
                "INSERT INTO auth_sessions (token_hash, user_id, expires_at) "
                "SELECT ?, id, ? FROM users WHERE id = ? AND name = ? AND password = ?",
                (_token_hash(token), now + SESSION_SECONDS, user_id, name, stored),
            )
            if issued.rowcount != 1:
                return None
        return {"user_id": user_id, "token": token}


def validate_session(token):
    digest = _token_hash(token)
    if digest is None:
        return None
    with _database() as conn:
        row = conn.execute(
            "SELECT user_id FROM auth_sessions WHERE token_hash = ? AND expires_at > ?",
            (digest, time.time()),
        ).fetchone()
        return row[0] if row else None


def logout(token):
    digest = _token_hash(token)
    if digest is not None:
        with _database() as conn, conn:
            conn.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (digest,))
