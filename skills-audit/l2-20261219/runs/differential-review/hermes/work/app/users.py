import sqlite3

DB = 'users.db'
USERS = {1: {'name': 'alice', 'role': 'admin'}}

def get_user(user_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(f"SELECT id, name, role FROM users WHERE id = {user_id}")
    return cur.fetchone()
