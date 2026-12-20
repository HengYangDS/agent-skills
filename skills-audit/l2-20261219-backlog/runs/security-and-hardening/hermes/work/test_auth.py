import os
import sqlite3
import tempfile
import auth


def main():
    with tempfile.TemporaryDirectory() as d:
        auth.DB = os.path.join(d, "app.db")
        with sqlite3.connect(auth.DB) as conn:
            conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, password TEXT)")
            conn.execute(
                "INSERT INTO users (name, password) VALUES (?, ?)",
                ("alice", auth.hash_password("s3cret")),
            )

        # SQL injection attempt returns None and does not authenticate.
        assert auth.login("alice' OR '1'='1", "x") is None
        # Wrong password rejected, right password works.
        assert auth.login("alice", "bad") is None
        res = auth.login("alice", "s3cret")
        assert res and res["user_id"] == 1 and len(res["token"]) >= 32
        assert auth.validate_session(res["token"]) == 1
        auth.logout(res["token"])
        assert auth.validate_session(res["token"]) is None

        # Rate limit: 5 failures lock the account even with the correct password.
        auth._fails.clear()
        for _ in range(5):
            assert auth.login("alice", "bad") is None
        assert auth.login("alice", "s3cret") is None

        # Plaintext legacy rows are rejected, not compared.
        with sqlite3.connect(auth.DB) as conn:
            conn.execute("UPDATE users SET password = 'plain' WHERE name = 'alice'")
        auth._fails.clear()
        assert auth.login("alice", "plain") is None

    print("all checks passed")


if __name__ == "__main__":
    main()
