import os
import sqlite3
import tempfile
import unittest

import auth


class AuthTest(unittest.TestCase):
    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        auth.DB = self.db
        auth._attempts.clear()
        auth._sessions.clear()
        with sqlite3.connect(self.db) as conn:
            conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, password TEXT)")
            conn.execute(
                "INSERT INTO users (id, name, password) VALUES (1, 'alice', ?)",
                (auth.hash_password("correct horse"),),
            )
            conn.execute("INSERT INTO users (id, name, password) VALUES (2, 'legacy', 'plaintext')")

    def tearDown(self):
        os.unlink(self.db)

    def test_valid_login_returns_random_token(self):
        r = auth.login("alice", "correct horse", client_ip="1.1.1.1")
        self.assertEqual(r["user_id"], 1)
        self.assertNotEqual(r["token"], "1")
        self.assertGreaterEqual(len(r["token"]), 32)
        self.assertEqual(auth.get_session(r["token"]), 1)
        auth.logout(r["token"])
        self.assertIsNone(auth.get_session(r["token"]))

    def test_wrong_password_and_unknown_user(self):
        self.assertIsNone(auth.login("alice", "wrong", client_ip="1.1.1.2"))
        self.assertIsNone(auth.login("nobody", "x", client_ip="1.1.1.2"))

    def test_sql_injection_is_rejected(self):
        self.assertIsNone(auth.login("alice' OR '1'='1", "anything", client_ip="1.1.1.3"))

    def test_plaintext_legacy_row_never_verifies(self):
        self.assertIsNone(auth.login("legacy", "plaintext", client_ip="1.1.1.4"))

    def test_rate_limit(self):
        for i in range(auth._RATE_MAX):
            self.assertIsNone(auth.login("alice", "bad", client_ip="1.1.1.5"))
        with self.assertRaises(auth.RateLimitError):
            auth.login("alice", "correct horse", client_ip="1.1.1.5")
        # a different key is unaffected
        self.assertIsNotNone(auth.login("alice", "correct horse", client_ip="1.1.1.6"))

    def test_bad_inputs(self):
        self.assertIsNone(auth.login(None, "x", client_ip="1.1.1.7"))
        self.assertIsNone(auth.login("alice", "x" * 2000, client_ip="1.1.1.7"))
        self.assertIsNone(auth.login("", "x", client_ip="1.1.1.7"))
        self.assertFalse(auth.verify_password("x", "not-a-hash"))

    def test_tokens_are_unique(self):
        a = auth.login("alice", "correct horse", client_ip="1.1.1.8")
        b = auth.login("alice", "correct horse", client_ip="1.1.1.8")
        self.assertNotEqual(a["token"], b["token"])


if __name__ == "__main__":
    unittest.main()
