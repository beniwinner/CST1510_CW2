
"""
schema.py - Week 10: create the database tables.
"""


def create_user_table(conn):
    """Create the users table if it does not already exist."""

    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT NOT NULL DEFAULT 'user'
                          CHECK (role IN ('user', 'admin'))
        )
    """)

    conn.commit()
